// Shared by the Worker (live list) and tools/snapshot.mjs (bundled fallback).
// Pay and referral-reward fields from the source are dropped here on purpose: they never reach the site.
export const REF = 'b4c05262-bf90-4367-9b47-604a265ad0e3';
export const FIELDS = {
  health: 'Healthcare', law: 'Law', software: 'Software and AI', science: 'Science and maths',
  finance: 'Finance and tax', business: 'Business and sales', trades: 'Engineering, trades and claims',
  language: 'Languages and audio', design: 'Design and media', education: 'Education',
  defence: 'Defence and security', general: 'General and video tasks',
};
const SLUG = {
  medicine: 'health', law: 'law', 'software-engineering': 'software', 'ai-machine-learning': 'software',
  cybersecurity: 'software', 'data-analysis': 'software', 'sciences-research': 'science', finance: 'finance',
  'sales-marketing': 'business', 'business-operations': 'business', 'retail-hospitality': 'business',
  'applied-engineering': 'trades', 'skilled-trades-construction': 'trades', 'language-audio': 'language',
  'arts-design': 'design', education: 'education', robotics: 'general', generalist: 'general',
};
// "other" is about a third of the source list, so sort it by title. First match wins.
const RULES = [
  [/legal expert|military legal|attorney|lawyer/i, 'law'],
  [/militar|defen[cs]e|intelligence (expert|analyst)|national security|munition|firearm|naval|geopolitical|\bSME\b|humanitarian/i, 'defence'],
  [/\btax\b|accounting|\bCPA\b/i, 'finance'],
  [/software|deployment|coding|\bIT\b|game developer|media programmer/i, 'software'],
  [/\bMD\b|health|clinical/i, 'health'],
  [/materials science|astronom|physics|chemis/i, 'science'],
  [/claims|inspect|surveyor|engineer|\bCAM\b|CAD\b|elevator|trades|construction|industrial|cargo|lumber|vehicle|fire officer|fleet|architect|flight|NDT|parts/i, 'trades'],
  [/ui\/ux|designer|editor|video|audio/i, 'design'],
  [/recruiter|procurement|HR |human resources|equal employment|auction|government|project lead|citation/i, 'business'],
];
// Roles that ask people to hand over their own tax records, not to do work. Left off the site.
const SKIP = /tax ?payer/i;
export function clean(raw) {
  const seen = new Set();
  return raw.filter(r => r && /^[0-9a-f-]{36}$/.test(r.job_id) && r.job_name && !SKIP.test(r.job_name)
      && !seen.has(r.job_id) && seen.add(r.job_id))
    .map(r => {
      const t = String(r.job_name).replace(/\s+/g, ' ').trim();
      let f = SLUG[r.domain_slug];
      if (!f) f = (RULES.find(([re]) => re.test(t)) || [0, 'general'])[1];
      return { id: r.job_id, t, f, s: (r.skills || []).slice(0, 3).map(x => String(x).trim()), d: String(r.date_posted || '').slice(0, 10) };
    })
    .sort((a, b) => b.d.localeCompare(a.d));
}
