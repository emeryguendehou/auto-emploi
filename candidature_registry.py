"""Local bridge for Codex searches; never sends applications or calls Notion.

python candidature_registry.py check|propose|attempt|submitted --input offer.json
Input: titre, entreprise, localisation, lien, optional reference, type_contrat,
at (ISO date/time), evidence (required for submitted), context.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import unicodedata
from urllib.parse import urlsplit, parse_qsl, urlencode
from datetime import datetime

DEFAULT_DB = Path(__file__).resolve().parent / 'data' / 'jobs_global.json'


def norm(value):
    text = unicodedata.normalize('NFKD', str(value or '')).casefold()
    return ' '.join(re.findall(r'[a-z0-9]+', text))


def url_key(value):
    p = urlsplit(value or '')
    host = p.netloc.lower().removeprefix('www.')
    if host.endswith('linkedin.com'):
        match = re.search(r'/jobs/view/(?:[^/]*-)?(\d+)/?', p.path)
        if match:
            return 'linkedin:' + match.group(1)
    query = [(k, v) for k, v in parse_qsl(p.query)
             if not k.lower().startswith(('utm_', 'tracking', 'referral'))
             and k.lower() not in {'source', 'ref', 'trk', 'from'}]
    return host + p.path.rstrip('/') + ('?' + urlencode(sorted(query)) if query else '')


def matches(jobs, offer):
    exact, possible = [], []
    for key, job in jobs.items():
        same_company = norm(job.get('entreprise')) == norm(offer['entreprise'])
        same_title = norm(job.get('titre')) == norm(offer['titre'])
        urls = [job.get('lien', '')] + job.get('registry_urls', [])
        refs = [job.get('reference', '')] + job.get('registry_references', [])
        same_url = bool(offer.get('lien')) and url_key(offer['lien']) in [url_key(u) for u in urls if u]
        same_ref = same_company and bool(offer.get('reference')) and offer['reference'] in refs
        same_identity = same_company and same_title and norm(job.get('localisation')) == norm(offer.get('localisation'))
        if same_url or same_ref or same_identity:
            exact.append(key)
        elif same_company and same_title:
            possible.append(key)
    return exact, possible


def status(job):
    if job.get('postule'):
        return 'already_submitted'
    if job.get('registry_attempt_at'):
        return 'attempt_unresolved'
    if job.get('registry_first_proposed_at'):
        return 'already_proposed'
    return 'known_not_proposed'


def process(data, offer, action):
    for field in ('titre', 'entreprise', 'lien'):
        if not str(offer.get(field, '')).strip():
            raise ValueError('Missing ' + field)
    jobs = data['jobs']
    exact, possible = matches(jobs, offer)
    result = {'matches': [{'id': k, 'status': status(jobs[k])} for k in exact],
              'possible_duplicates': possible}
    blocked = any(status(jobs[k]) != 'known_not_proposed' for k in exact)
    result['can_propose_as_new'] = not blocked and not possible and len(exact) <= 1
    if action == 'check':
        return result
    if len(exact) > 1 or possible:
        raise ValueError('Ambiguous duplicate: inspect registry before writing')
    key = exact[0] if exact else '|'.join(str(offer.get(f, '')).lower().strip()
                                         for f in ('titre', 'entreprise', 'localisation'))
    old = jobs.get(key, {})
    at = offer.get('at') or datetime.now().astimezone().isoformat(timespec='seconds')
    datetime.fromisoformat(at)
    if action == 'submitted' and not offer.get('evidence'):
        raise ValueError('A confirmed submission requires evidence')
    # A user may explicitly resume a recommendation that was only classified
    # as sent. Never allow this exception for a real or unresolved submission.
    classified_only = (
        offer.get('explicit_resume_classified_only') is True
        and old.get('registry_submission_date_unknown') is True
        and not old.get('date_postule')
        and not old.get('registry_submitted_at')
        and not old.get('registry_attempt_at')
        and all(e.get('action') != 'submitted' or
                'envoi ATS non vérifié' in e.get('evidence', '')
                for e in old.get('registry_events', []))
    )
    if action == 'attempt' and ((old.get('postule') and not classified_only) or old.get('registry_attempt_at')):
        raise ValueError('Already submitted or unresolved attempt: no automatic retry')
    job = jobs.setdefault(key, {f: offer.get(f, '') for f in
                               ('titre', 'entreprise', 'localisation', 'lien', 'type_contrat')})
    job.setdefault('job_id', key)
    job.setdefault('source', 'Codex')
    for field, value in [('registry_urls', offer['lien']),
                         ('registry_references', offer.get('reference'))]:
        if value and value not in job.setdefault(field, []):
            job[field].append(value)
    if action == 'propose':
        previous = job.get('registry_first_proposed_at')
        if not previous or at < previous:
            job['registry_first_proposed_at'] = at
    elif action == 'attempt':
        job['registry_attempt_at'] = at
    elif action == 'submitted':
        # Preserve dates and existing facts on repeated calls.
        job['postule'] = True
        if offer.get('submission_date_unknown'):
            job.setdefault('registry_confirmed_at', at)
            if not job.get('date_postule'):
                job['registry_submission_date_unknown'] = True
        else:
            job.setdefault('date_postule', at[:10])
            job.setdefault('registry_submitted_at', at)
            job.pop('registry_submission_date_unknown', None)
        job.pop('registry_attempt_at', None)
    event = {'action': action, 'at': at, 'evidence': offer.get('evidence', ''),
             'context': offer.get('context', '')}
    history = job.setdefault('registry_events', [])
    if event not in history:
        history.append(event)
    result.update(id=key, status=status(job))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['init', 'check', 'propose', 'attempt', 'submitted'])
    parser.add_argument('--input', type=Path)
    parser.add_argument('--db', type=Path, default=DEFAULT_DB)
    args = parser.parse_args()
    if args.action == 'init':
        args.db.parent.mkdir(parents=True, exist_ok=True)
        try:
            with args.db.open('x', encoding='utf-8') as stream:
                json.dump({'jobs': {}, 'metadata': {'total_jobs': 0}}, stream)
        except FileExistsError:
            parser.exit(1, 'Ce registre existe déjà. Initialisation annulée.\n')
        return
    if args.input is None:
        parser.error('--input est requis pour cette action')
    original = args.db.read_bytes()  # Fail closed if missing/corrupt; never replace with empty data.
    data = json.loads(original.decode('utf-8-sig'))
    if not isinstance(data.get('jobs'), dict):
        raise ValueError('Invalid registry schema')
    offers = json.loads(args.input.read_text(encoding='utf-8-sig'))
    if isinstance(offers, dict):
        offers = [offers]
    results = [process(data, offer, args.action) for offer in offers]
    if args.action != 'check':
        data.setdefault('metadata', {})['total_jobs'] = len(data['jobs'])
        data['metadata']['last_updated'] = datetime.now().astimezone().date().isoformat()
        # Keep a recoverable original and reject changes observed during this operation.
        digest = hashlib.sha256(original).hexdigest()
        backup = args.db.parent / 'registry_backups' / (digest + '.json')
        backup.parent.mkdir(exist_ok=True)
        if not backup.exists():
            backup.write_bytes(original)
        handle, temp = tempfile.mkstemp(dir=args.db.parent, suffix='.registry.tmp')
        try:
            with os.fdopen(handle, 'w', encoding='utf-8') as stream:
                json.dump(data, stream, ensure_ascii=False, indent=2)
            if args.db.read_bytes() != original:
                raise RuntimeError('Registry changed concurrently; reload before retrying')
            os.replace(temp, args.db)
        finally:
            if os.path.exists(temp):
                os.unlink(temp)
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
