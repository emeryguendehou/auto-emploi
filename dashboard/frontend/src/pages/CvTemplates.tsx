import { useCallback, useEffect, useRef, useState } from 'react';
import { motion } from 'framer-motion';
import { Save, Check, Search } from 'lucide-react';
import PageHeader from '../components/PageHeader';
import Toast from '../components/Toast';
import {
  fetchCvTemplateOptions, fetchCvTemplatePrefs, saveCvTemplatePrefs, cvPreviewUrl,
  type CvTemplateOptions, type CvRenderPrefs, type CvTemplatePreviewHint,
} from '../api/api';

const MARKETS: { id: string; label: string }[] = [
  { id: 'fr', label: 'France' },
  { id: 'ca-qc', label: 'Québec (FR)' },
  { id: 'ca-en', label: 'Canada (EN)' },
  { id: 'intl', label: 'International' },
];

// Dimensions de page à 96dpi, pour mettre le CV entier à l'échelle dans l'aperçu.
const PAGE_PX: Record<string, { w: number; h: number }> = {
  A4: { w: 794, h: 1123 },
  letter: { w: 816, h: 1056 },
};

/** Vignette abstraite (bande d'en-tête / barre latérale / lignes de texte),
 * pour distinguer les 28 gabarits d'un coup d'œil sans charger 28 aperçus HTML. */
function TemplateThumb({ preview }: { preview: CvTemplatePreviewHint }) {
  const sideFirst = preview.sidebar_side === 'left';
  const sideBlock = <div className="tpl-thumb-side" style={{ background: preview.accent }} />;
  const mainBlock = (
    <div className="tpl-thumb-main">
      <div className="tpl-thumb-line" style={{ width: '75%', background: preview.header !== 'none' ? '#ccc' : preview.accent, opacity: preview.header !== 'none' ? 1 : 0.55 }} />
      <div className="tpl-thumb-line" style={{ width: '50%' }} />
      <div className="tpl-thumb-gap" />
      <div className="tpl-thumb-line" style={{ width: '90%' }} />
      <div className="tpl-thumb-line" style={{ width: '82%' }} />
      <div className="tpl-thumb-line" style={{ width: '60%' }} />
      <div className="tpl-thumb-gap" />
      <div className="tpl-thumb-line" style={{ width: '85%' }} />
      <div className="tpl-thumb-line" style={{ width: '70%' }} />
    </div>
  );
  return (
    <div className="tpl-thumb" style={{ textAlign: preview.name_align === 'center' && preview.header === 'none' ? 'center' : undefined }}>
      {preview.header !== 'none' && (
        <div
          className="tpl-thumb-band"
          style={{ background: preview.header === 'band' ? preview.accent : `${preview.accent}2e` }}
        />
      )}
      <div className="tpl-thumb-body">
        {preview.sidebar_side && sideFirst && sideBlock}
        {mainBlock}
        {preview.sidebar_side && !sideFirst && sideBlock}
      </div>
    </div>
  );
}

/** Aperçu du CV entier mis à l'échelle pour tenir dans le panneau (au lieu
 * d'un cadre qui ne montre qu'un morceau de la page en taille réelle). */
function ScaledPreview({ src, paperFormat }: { src: string; paperFormat: string }) {
  const wrapRef = useRef<HTMLDivElement>(null);
  const [scale, setScale] = useState(0.32);
  const page = PAGE_PX[paperFormat] ?? PAGE_PX.A4;

  useEffect(() => {
    const el = wrapRef.current;
    if (!el) return;
    const update = () => { if (el.clientWidth > 0) setScale(el.clientWidth / page.w); };
    update();
    const ro = new ResizeObserver(update);
    ro.observe(el);
    return () => ro.disconnect();
  }, [page.w]);

  return (
    <div ref={wrapRef} className="cvtpl-preview-frame" style={{ height: Math.round(page.h * scale) }}>
      <div className="cvtpl-preview-scaler" style={{ width: page.w, height: page.h, transform: `scale(${scale})` }}>
        <iframe key={src} src={src} title="Aperçu du CV" style={{ width: page.w, height: page.h }} />
      </div>
    </div>
  );
}

export default function CvTemplates() {
  const [options, setOptions] = useState<CvTemplateOptions | null>(null);
  const [prefs, setPrefs] = useState<Record<string, CvRenderPrefs> | null>(null);
  const [market, setMarket] = useState('fr');
  const [saving, setSaving] = useState(false);
  const [toast, setToast] = useState<string | null>(null);
  const [toastType, setToastType] = useState<'success' | 'error'>('success');
  const [templateQuery, setTemplateQuery] = useState('');

  useEffect(() => {
    Promise.all([fetchCvTemplateOptions(), fetchCvTemplatePrefs()])
      .then(([opts, p]) => { setOptions(opts); setPrefs(p.prefs); })
      .catch(() => { setToastType('error'); setToast('Impossible de charger les modèles de CV'); });
  }, []);

  const update = useCallback((patch: Partial<CvRenderPrefs>) => {
    setPrefs(prev => prev && { ...prev, [market]: { ...prev[market], ...patch } });
  }, [market]);

  const onSave = useCallback(async () => {
    if (!prefs) return;
    setSaving(true);
    try {
      const r = await saveCvTemplatePrefs(prefs);
      if (r.ok) { setToastType('success'); setToast('Réglages de CV enregistrés'); }
      else { setToastType('error'); setToast(r.error || "Échec de l'enregistrement"); }
    } catch (e) {
      setToastType('error'); setToast(String(e));
    } finally {
      setSaving(false);
    }
  }, [prefs]);

  if (!options || !prefs) {
    return (
      <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
        <PageHeader title="Modèles CV" description="Choisissez l'apparence des CV générés, par marché." />
        <p className="empty-note">Chargement…</p>
      </motion.div>
    );
  }

  const cur = prefs[market];
  const q = templateQuery.trim().toLowerCase();
  const visibleTemplates = q
    ? options.templates.filter(t => t.label.toLowerCase().includes(q) || t.description?.toLowerCase().includes(q))
    : options.templates;
  const currentTemplate = options.templates.find(t => t.id === cur.template);

  return (
    <motion.div initial={{ opacity: 0, y: 4 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.25 }}>
      <PageHeader
        title="Modèles CV"
        description="Le contenu vient toujours de « Mon CV » — ici, vous choisissez seulement le gabarit, la couleur, la police, le format papier et la photo appliqués par défaut selon le marché de l'offre. Un CV généré depuis Offres peut toujours surcharger le gabarit au cas par cas."
      />
      <Toast message={toast} type={toastType} onDone={() => setToast(null)} />

      <div className="cvtpl-tabs">
        {MARKETS.map(m => (
          <button
            key={m.id}
            className={`cvtpl-tab${market === m.id ? ' active' : ''}`}
            onClick={() => setMarket(m.id)}
          >
            {m.label}
          </button>
        ))}
      </div>

      <div className="cvtpl-layout">
        <div className="card">
          <div className="cvtpl-grid-head">
            <h3>Gabarit <span className="field-hint">({options.templates.length})</span></h3>
            <div className="cvtpl-search">
              <Search size={13} strokeWidth={2} />
              <input
                type="text" placeholder="Rechercher…" value={templateQuery}
                onChange={e => setTemplateQuery(e.target.value)}
              />
            </div>
          </div>
          <div className="cvtpl-grid cvtpl-grid-scroll">
            {visibleTemplates.map(t => (
              <button
                key={t.id}
                className={`cvtpl-card${cur.template === t.id ? ' active' : ''}`}
                title={t.description}
                onClick={() => update({ template: t.id })}
              >
                <TemplateThumb preview={t.preview} />
                <div className="cvtpl-card-head">
                  <span>{t.label}</span>
                  {cur.template === t.id && <Check size={13} strokeWidth={2.6} />}
                </div>
              </button>
            ))}
          </div>

          <h3 style={{ marginTop: 18 }}>Couleur</h3>
          <div className="cvtpl-swatches">
            {options.palettes.map(p => (
              <button
                key={p.id}
                title={p.label}
                className={`cvtpl-swatch${cur.color === p.id ? ' active' : ''}`}
                style={{ background: p.hex }}
                onClick={() => update({ color: p.id })}
              />
            ))}
          </div>

          <div className="pm-grid" style={{ marginTop: 18 }}>
            <div className="pm-field">
              <label className="pm-label">Police</label>
              <select className="pm-input" value={cur.font} onChange={e => update({ font: e.target.value })}>
                {options.fonts.map(f => <option key={f.id} value={f.id}>{f.label}</option>)}
              </select>
            </div>
            <div className="pm-field">
              <label className="pm-label">Format papier</label>
              <select className="pm-input" value={cur.paper_format} onChange={e => update({ paper_format: e.target.value })}>
                {options.paper_formats.map(f => <option key={f.id} value={f.id}>{f.label}</option>)}
              </select>
            </div>
          </div>

          <label className="pm-check" style={{ marginTop: 14 }}>
            <input
              type="checkbox"
              checked={cur.show_photo}
              onChange={e => update({ show_photo: e.target.checked })}
            />
            Afficher la photo (désactivé par défaut sur tous les marchés)
          </label>

          <button className="btn btn-primary" onClick={onSave} disabled={saving} style={{ marginTop: 18 }}>
            <Save size={14} strokeWidth={1.8} /> {saving ? 'Enregistrement…' : 'Enregistrer les réglages'}
          </button>
        </div>

        <div className="card cvtpl-preview-card">
          <h3>Aperçu — {currentTemplate?.label} · {MARKETS.find(m => m.id === market)?.label}</h3>
          <ScaledPreview
            key={`${market}-${cur.template}-${cur.color}-${cur.font}-${cur.paper_format}-${cur.show_photo}`}
            src={cvPreviewUrl(market, cur)}
            paperFormat={cur.paper_format}
          />
        </div>
      </div>
    </motion.div>
  );
}
