import { useState, useEffect, useCallback } from 'react';
import { motion } from 'framer-motion';
import { Plus, Trash2, Building2, BellRing, Timer } from 'lucide-react';
import PageHeader from '../components/PageHeader';
import Toast from '../components/Toast';
import {
  fetchCompanyExclusions, addCompanyExclusion, removeCompanyExclusion,
  fetchNotifications, markNotificationsRead,
  type CompanyExclusion, type Notification,
} from '../api/api';

/** Jours restants avant expiration (négatif = déjà passé, cas transitoire). */
function daysLeft(expiresAt: string): number {
  const end = new Date(`${expiresAt}T00:00:00`).getTime();
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  return Math.round((end - today.getTime()) / 86_400_000);
}

function remainingLabel(days: number): { text: string; tone: string } {
  if (days <= 0) return { text: "expire aujourd'hui", tone: 'badge-red' };
  if (days === 1) return { text: 'expire demain', tone: 'badge-red' };
  if (days <= 30) return { text: `${days} jours restants`, tone: 'badge-amber' };
  const months = Math.round(days / 30);
  return { text: `~${months} mois restants`, tone: 'badge-gray' };
}

export default function CompanyExclusions() {
  const [exclusions, setExclusions] = useState<CompanyExclusion[]>([]);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [company, setCompany] = useState('');
  const [months, setMonths] = useState(6);
  const [maxMonths, setMaxMonths] = useState(12);
  const [minMonths, setMinMonths] = useState(1);
  const [saving, setSaving] = useState(false);
  const [toast, setToast] = useState<string | null>(null);
  const [toastType, setToastType] = useState<'success' | 'error'>('success');

  const load = useCallback(async () => {
    const data = await fetchCompanyExclusions();
    setExclusions(data.exclusions);
    setMinMonths(data.min_months);
    setMaxMonths(data.max_months);
    return data;
  }, []);

  useEffect(() => {
    load()
      .then(d => setMonths(m => (m === 6 ? d.default_months : m)))
      .catch(() => {});
    // Les notifications non lues signalent les carences arrivées à échéance.
    fetchNotifications()
      .then(n => setNotifications(n.notifications.filter(x => !x.read)))
      .catch(() => {});
  }, [load]);

  const handleAdd = useCallback(async () => {
    const name = company.trim();
    if (!name) {
      setToastType('error');
      setToast("Saisissez le nom d'une entreprise.");
      return;
    }
    setSaving(true);
    try {
      const r = await addCompanyExclusion(name, months);
      if (!r.ok) throw new Error(r.error || 'Échec de l’ajout');
      await load();
      setCompany('');
      setToastType('success');
      setToast(`${name} exclue pour ${months} mois`);
    } catch (e) {
      setToastType('error');
      setToast(String(e instanceof Error ? e.message : e));
    } finally {
      setSaving(false);
    }
  }, [company, months, load]);

  const handleRemove = useCallback(async (entry: CompanyExclusion) => {
    // Retrait optimiste, rollback si le backend refuse.
    const previous = exclusions;
    setExclusions(prev => prev.filter(e => e.company_norm !== entry.company_norm));
    try {
      await removeCompanyExclusion(entry.company);
      setToastType('success');
      setToast(`${entry.company} n'est plus exclue`);
    } catch (e) {
      setExclusions(previous);
      setToastType('error');
      setToast(String(e));
    }
  }, [exclusions]);

  const dismissNotifications = useCallback(async () => {
    const ids = notifications.map(n => n.id);
    setNotifications([]);
    try {
      await markNotificationsRead(ids);
    } catch {
      /* purement cosmétique : on ne restaure pas le bandeau en cas d'échec */
    }
  }, [notifications]);

  return (
    <motion.div initial={{ opacity: 0, y: 4 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.25 }}>
      <PageHeader
        title="Exclusions entreprises"
        description="Met une entreprise de côté le temps de sa période de carence. Ses offres sont ignorées au scrape et au scoring, puis reprises automatiquement à l'échéance."
      />
      <Toast message={toast} type={toastType} onDone={() => setToast(null)} />

      {notifications.length > 0 && (
        <div className="doc-note warn" style={{ display: 'flex', alignItems: 'flex-start', gap: 10 }}>
          <BellRing size={15} strokeWidth={1.8} style={{ flexShrink: 0, marginTop: 2 }} />
          <div style={{ flex: 1 }}>
            {notifications.map(n => (
              <div key={n.id} style={{ marginBottom: 4 }}>{n.message}</div>
            ))}
          </div>
          <button className="btn btn-ghost btn-sm" onClick={dismissNotifications}>
            J'ai vu
          </button>
        </div>
      )}

      <div className="card">
        <h3>Ajouter une entreprise</h3>
        <p className="field-hint">
          La casse et les accents sont ignorés. Le nom saisi couvre aussi les filiales qui le contiennent
          (« Sopra Steria » attrape « Sopra Steria Group »). Réutiliser un nom déjà listé relance sa carence.
        </p>
        <div className="pm-grid ce-add-grid">
          <div className="pm-field" style={{ marginBottom: 0 }}>
            <label className="pm-label" htmlFor="company-name">Entreprise</label>
            <input
              id="company-name"
              className="pm-input"
              value={company}
              placeholder="Ex. Capgemini"
              onChange={e => setCompany(e.target.value)}
              onKeyDown={e => { if (e.key === 'Enter') handleAdd(); }}
            />
          </div>
          <div className="pm-field" style={{ marginBottom: 0 }}>
            <label className="pm-label" htmlFor="company-months">Durée d'exclusion</label>
            <select
              id="company-months"
              className="pm-input"
              value={months}
              onChange={e => setMonths(Number(e.target.value))}
            >
              {Array.from({ length: maxMonths - minMonths + 1 }, (_, i) => minMonths + i).map(m => (
                <option key={m} value={m}>{m} mois{m === 6 ? ' (défaut)' : ''}</option>
              ))}
            </select>
          </div>
        </div>
        <div className="btn-group">
          <button className="btn btn-primary" onClick={handleAdd} disabled={saving}>
            <Plus size={14} strokeWidth={1.8} /> Ajouter à la liste
          </button>
        </div>
      </div>

      <div className="card">
        <h3>Entreprises exclues</h3>
        {exclusions.length === 0 ? (
          <div className="empty-state">
            <Building2 size={22} strokeWidth={1.5} />
            <p className="empty-note">Aucune entreprise exclue — toutes les offres sont prises en compte.</p>
          </div>
        ) : (
          <>
            <p className="table-meta">
              {exclusions.length} entreprise(s) · la plus proche de l'échéance d'abord
            </p>
            <div className="table-wrap">
              <table className="table">
                <thead>
                  <tr>
                    <th>Entreprise</th>
                    <th>Ajoutée le</th>
                    <th>Durée</th>
                    <th>Expire le</th>
                    <th>Échéance</th>
                    <th>Offres en attente</th>
                    <th />
                  </tr>
                </thead>
                <tbody>
                  {exclusions.map(e => {
                    const left = remainingLabel(daysLeft(e.expires_at));
                    return (
                      <tr key={e.company_norm}>
                        <td style={{ fontWeight: 500 }}>{e.company}</td>
                        <td className="td-num td-dim" style={{ whiteSpace: 'nowrap' }}>{e.added_at}</td>
                        <td className="td-num td-dim">{e.months} mois</td>
                        <td className="td-num" style={{ whiteSpace: 'nowrap' }}>{e.expires_at}</td>
                        <td><span className={`badge ${left.tone}`}>{left.text}</span></td>
                        <td className="td-num td-dim">{e.held_offers || '—'}</td>
                        <td>
                          <button
                            className="row-action row-action-danger"
                            title={`Lever l'exclusion de ${e.company}`}
                            onClick={() => handleRemove(e)}
                          >
                            <Trash2 size={13} strokeWidth={1.8} />
                          </button>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </>
        )}
      </div>

      <p className="field-hint" style={{ display: 'inline-flex', alignItems: 'center', gap: 6 }}>
        <Timer size={13} strokeWidth={1.8} />
        Les offres retenues ne sont pas éliminées : elles restent non scorées et repassent au scoring
        dès l'expiration, sans consommer de quota LLM entre-temps.
      </p>
    </motion.div>
  );
}
