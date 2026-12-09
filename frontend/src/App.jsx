import { useEffect, useState } from 'react';
import {
  ArrowDownRight, ArrowRight, BriefcaseBusiness, Building2, Check, ChevronDown,
  CircleHelp, Clock3, Compass, Download, FilePlus2, FileText, Filter, LayoutDashboard,
  LogOut, MapPin, Search, Send, Sparkles, UsersRound, UserRound, X, Pencil, Trash2,
} from 'lucide-react';
import { apiRequest } from './api.js';

const dateLabel = (value) => value
  ? new Intl.DateTimeFormat('en', { month: 'short', day: 'numeric', year: 'numeric' }).format(new Date(value))
  : 'No deadline';

const profileSkipKey = (userId) => `jobs-portal-profile-skipped-${userId}`;
const isProfileSkipped = (userId) => Boolean(userId && localStorage.getItem(profileSkipKey(userId)) === 'true');
const organizationNameForJob = (job) =>
  job?.organization_name || job?.recruiter?.organization_name || job?.recruiter?.organization?.name ||
  job?.organization?.name || job?.company_name || 'Organization details not available';

function extractApnaRows(payload) {
  if (Array.isArray(payload)) return payload;
  if (!payload || typeof payload !== 'object') return [];
  for (const key of ['jobs', 'results', 'items', 'records', 'job_list', 'data']) {
    const value = payload[key];
    if (Array.isArray(value)) return value;
    if (value && typeof value === 'object') {
      const nested = extractApnaRows(value);
      if (nested.length) return nested;
    }
  }
  return [];
}

function normalizeApnaJob(job, index) {
  const company = job.company || job.organization || job.employer || {};
  const link = job.public_url || job.public_url_v2 || job.application_url || job.job_application_url || job.apply_url || job.job_url || job.redirect_url ||
    job.external_url || job.url || job.job_link || job.apply_link || job.application_link ||
    job?.application?.url || job?.links?.apply || job?.links?.application || '';
  const skillsValue = job.skills || job.skill_names || job.required_skills || [];
  const skills = Array.isArray(skillsValue) ? skillsValue.map((item) => typeof item === 'string' ? item : item?.name).filter(Boolean).join(', ') : String(skillsValue || '');
  return {
    ...job,
    id: `apna-${job.id || job.job_id || job.uuid || index}`,
    source: 'apna',
    title: job.title || job.job_title || job.designation || 'Job opportunity',
    organization_name: job.company_name || job.organization_name || company.name || company.company_name || 'Apna employer',
    location: job.location || job.location_name || job.city || job.address || 'Location not specified',
    salary_range: job.salary_range || job.salary || job.salary_text || '',
    min_experience_years: job.min_experience_years ?? job.min_experience ?? job.experience_min ?? null,
    deadline: job.deadline || job.application_deadline || job.expiry || null,
    created_at: job.created_at || job.published_at || job.posted_at || null,
    description: job.description || job.job_description || job.summary || 'View the full job details on Apna.',
    skills,
    application_url: link,
  };
}

function AuthScreen({ onAuthenticated }) {
  const [mode, setMode] = useState('login');
  const [role, setRole] = useState('candidate');
  const [form, setForm] = useState({ name: '', email: '', password: '' });
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const update = (event) => setForm({ ...form, [event.target.name]: event.target.value });

  async function submit(event) {
    event.preventDefault(); setError(''); setBusy(true);
    try {
      if (mode === 'register') await apiRequest('/auth/register', { method: 'POST', body: JSON.stringify({ ...form, role }) });
      const result = await apiRequest('/auth/login', { method: 'POST', body: JSON.stringify({ email: form.email, password: form.password }) });
      onAuthenticated(result);
    } catch (requestError) { setError(requestError.message); }
    finally { setBusy(false); }
  }

  return <main className="auth-page">
    <section className="auth-story" aria-label="Common Ground">
      <div className="auth-story-top"><a className="brand brand-light" href="#home"><span className="brand-mark"><span /><span /><span /></span><span>common<span className="brand-weight">ground</span></span></a><span className="story-edition">WORK, WELL MATCHED / 2026</span></div>
      <div className="story-copy"><span className="eyebrow eyebrow-light"><Sparkles size={14} /> A more human way to hire</span><h1>Good work<br />finds its people.</h1><p>Less scrolling. Better conversations. The right next step for wherever you are in your working life.</p><div className="story-note"><span className="note-line" />Built around people, not paperwork.</div></div>
      <div className="story-bottom"><span>THE WORKING WORLD, A LITTLE CLOSER.</span><ArrowDownRight size={19} /></div><div className="story-shape shape-one" /><div className="story-shape shape-two" />
    </section>
    <section className="auth-form-side">
      <div className="auth-mobile-brand"><span className="brand-mark"><span /><span /><span /></span> common<span className="brand-weight">ground</span></div>
      <div className="auth-form-wrap"><div className="auth-heading"><span className="eyebrow">YOUR NEXT CHAPTER</span><h2>{mode === 'login' ? 'Welcome back.' : 'Let’s get started.'}</h2><p>{mode === 'login' ? 'Sign in to pick up where you left off.' : 'Create an account and make your next move.'}</p></div>
        <div className="auth-switch" role="tablist" aria-label="Account access"><button className={mode === 'login' ? 'selected' : ''} onClick={() => { setMode('login'); setError(''); }} role="tab" aria-selected={mode === 'login'}>Sign in</button><button className={mode === 'register' ? 'selected' : ''} onClick={() => { setMode('register'); setError(''); }} role="tab" aria-selected={mode === 'register'}>Create account</button></div>
        <form className="auth-form" onSubmit={submit}>
          {mode === 'register' && <label>Your name<input name="name" value={form.name} onChange={update} placeholder="e.g. Alex Morgan" autoComplete="name" required /></label>}
          {mode === 'register' && <fieldset className="role-field"><legend>I’m here as a</legend><div className="role-options"><button type="button" className={role === 'candidate' ? 'role-option active' : 'role-option'} onClick={() => setRole('candidate')}><UsersRound size={17} /> Candidate</button><button type="button" className={role === 'recruiter' ? 'role-option active' : 'role-option'} onClick={() => setRole('recruiter')}><Building2 size={17} /> Recruiter</button></div></fieldset>}
          <label>Email address<input name="email" type="email" value={form.email} onChange={update} placeholder="you@example.com" autoComplete="email" required /></label><label>Password<input name="password" type="password" value={form.password} onChange={update} placeholder="At least 8 characters" autoComplete={mode === 'login' ? 'current-password' : 'new-password'} minLength={8} required /></label>
          {error && <div className="form-error" role="alert">{error}</div>}<button className="button button-dark auth-submit" type="submit" disabled={busy}>{busy ? 'Please wait…' : mode === 'login' ? 'Sign in' : 'Create account'} <ArrowRight size={17} /></button>
        </form><p className="auth-footnote"><CircleHelp size={14} /> Your information stays yours. Always.</p>
      </div><span className="auth-copyright">COMMON GROUND © 2026</span>
    </section>
  </main>;
}


function ProfileModal({ user, required, onClose, onSave, onSkip }) {
  const [form, setForm] = useState(() => ({
    professional_title: user.professional_title || '',
    experience_years: user.experience_years ?? '',
    current_company: user.current_company || '',
    skills: user.skills || '',
    location: user.location || '',
    education: user.education || '',
    linkedin_url: user.linkedin_url || '',
    bio: user.bio || '',
    phone: user.phone || '',
    designation: user.designation || '',
    organization_name: user.organization_name || '',
    organization_website: user.organization_website || '',
    organization_industry: user.organization_industry || '',
    organization_size: user.organization_size || '',
    organization_address: user.organization_address || '',
    organization_description: user.organization_description || '',
  }));
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);
  const candidate = user.role === 'candidate';
  const update = (event) => setForm((current) => ({ ...current, [event.target.name]: event.target.value }));

  async function submit(event) {
    event.preventDefault();
    setError(''); setSaving(true);
    try { await onSave(form); }
    catch (saveError) { setError(saveError.message); }
    finally { setSaving(false); }
  }

  return <div className="modal-backdrop profile-backdrop">
    <section className="form-modal profile-modal" role="dialog" aria-modal="true" aria-labelledby="profile-title">
      <div className="modal-heading"><div><span className="eyebrow">{required ? 'ONE LAST STEP' : 'YOUR ACCOUNT'}</span><h2 id="profile-title">{required ? 'Complete your profile' : 'Edit your profile'}</h2><p className="modal-subtitle">{candidate ? 'Help recruiters understand your experience and the roles you want.' : 'Tell candidates a little about your organization.'}</p></div>
        {!required && <button className="icon-button" type="button" onClick={onClose} aria-label="Close"><X size={20} /></button>}
      </div>
      <form className="job-form" onSubmit={submit}>
        {candidate ? <>
          <label>Current role / professional title<input name="professional_title" value={form.professional_title} onChange={update} placeholder="e.g. Data Engineer" required maxLength="150" /></label>
          <div className="form-two"><label>Years of experience<input name="experience_years" type="number" min="0" max="60" step="0.5" value={form.experience_years} onChange={update} placeholder="e.g. 2.5" required /></label><label>Current company <span className="optional">OPTIONAL</span><input name="current_company" value={form.current_company} onChange={update} placeholder="Company name" maxLength="150" /></label></div>
          <label>Skills <span className="optional">SEPARATE WITH COMMAS</span><textarea name="skills" rows="3" value={form.skills} onChange={update} placeholder="Python, SQL, PySpark, React" required maxLength="3000" /></label>
          <div className="form-two"><label>Preferred location<input name="location" value={form.location} onChange={update} placeholder="City, state or remote" required maxLength="150" /></label><label>Highest education <span className="optional">OPTIONAL</span><input name="education" value={form.education} onChange={update} placeholder="e.g. MCA" maxLength="150" /></label></div>
          <div className="form-two"><label>Phone <span className="optional">OPTIONAL</span><input name="phone" value={form.phone} onChange={update} placeholder="Phone number" maxLength="30" /></label><label>LinkedIn profile <span className="optional">OPTIONAL</span><input name="linkedin_url" type="url" value={form.linkedin_url} onChange={update} placeholder="https://linkedin.com/in/..." maxLength="255" /></label></div>
          <label>Short introduction <span className="optional">OPTIONAL</span><textarea name="bio" rows="3" value={form.bio} onChange={update} placeholder="A few lines about your experience and goals." maxLength="3000" /></label>
        </> : <>
          <label>Organization name<input name="organization_name" value={form.organization_name} onChange={update} placeholder="Company or organization name" required maxLength="180" /></label>
          <div className="form-two"><label>Your designation <span className="optional">OPTIONAL</span><input name="designation" value={form.designation} onChange={update} placeholder="e.g. Talent Acquisition Lead" maxLength="150" /></label><label>Industry<input name="organization_industry" value={form.organization_industry} onChange={update} placeholder="e.g. IT Services" required maxLength="120" /></label></div>
          <label>Organization address<input name="organization_address" value={form.organization_address} onChange={update} placeholder="Office address, city and state" required /></label>
          <div className="form-two"><label>Website <span className="optional">OPTIONAL</span><input name="organization_website" type="url" value={form.organization_website} onChange={update} placeholder="https://company.com" maxLength="255" /></label><label>Organization size <span className="optional">OPTIONAL</span><select name="organization_size" value={form.organization_size} onChange={update}><option value="">Select size</option><option>1–10 employees</option><option>11–50 employees</option><option>51–200 employees</option><option>201–500 employees</option><option>501–1,000 employees</option><option>1,000+ employees</option></select></label></div>
          <label>Contact phone <span className="optional">OPTIONAL</span><input name="phone" value={form.phone} onChange={update} placeholder="Phone number" maxLength="30" /></label>
          <label>About the organization <span className="optional">OPTIONAL</span><textarea name="organization_description" rows="3" value={form.organization_description} onChange={update} placeholder="Briefly describe your organization." maxLength="3000" /></label>
        </>}
        {error && <div className="form-error" role="alert">{error}</div>}
        <div className="modal-actions">{required ? <button type="button" className="button button-quiet profile-skip-action" onClick={onSkip}>Skip for now</button> : <button type="button" className="button button-quiet" onClick={onClose}>Cancel</button>}<button type="submit" className="button button-green" disabled={saving}>{saving ? 'Saving…' : required ? 'Save and continue' : 'Save profile'}</button></div>
      </form>
    </section>
  </div>;
}

function App() {
  const [user, setUser] = useState(null);
  const [checkingSession, setCheckingSession] = useState(true);
  const [profileModalOpen, setProfileModalOpen] = useState(false);
  const [logoutConfirmOpen, setLogoutConfirmOpen] = useState(false);
  const [view, setView] = useState('jobs');
  const [jobs, setJobs] = useState([]);
  const [metrics, setMetrics] = useState(null);
  const [applications, setApplications] = useState([]);
  const [appliedJobIds, setAppliedJobIds] = useState(new Set());
  const [filters, setFilters] = useState({ title: '', location: '', skills: '' });
  const [notice, setNotice] = useState(null);
  const [busy, setBusy] = useState(false);
  const [activeJob, setActiveJob] = useState(null);
  const [jobFormOpen, setJobFormOpen] = useState(false);
  const [editingJob, setEditingJob] = useState(null);
  const [savingJob, setSavingJob] = useState(false);
  const [selectedApplicants, setSelectedApplicants] = useState(null);
  const [applicantRows, setApplicantRows] = useState([]);
  const [applicationFormOpen, setApplicationFormOpen] = useState(false);
  const [applicationReady, setApplicationReady] = useState(false);
  const [resumeValidationMessage, setResumeValidationMessage] = useState('');
  const recruiter = user?.role === 'recruiter';

  function notify(message, kind = 'success') { setNotice({ message, kind }); window.setTimeout(() => setNotice(null), 4200); }
  function authenticate(result) {
    localStorage.setItem('jobs-portal-token', result.token);
    setUser(result.user); setView(result.user.role === 'recruiter' ? 'dashboard' : 'jobs');
    setProfileModalOpen(!result.user.profile_completed && !isProfileSkipped(result.user.id));
    notify(`Welcome, ${result.user.name.split(' ')[0]}.`);
  }
  async function signOut() {
    try {
      await apiRequest('/auth/logout', { method: 'POST' });
      clearLocalSession();
    } catch (error) {
      if (error.status === 401) clearLocalSession();
      else notify(error.message || 'Unable to end your session. Please try again.', 'error');
    }
  }
  function clearLocalSession() {
    localStorage.removeItem('jobs-portal-token');
    localStorage.removeItem('jobs-portal-user');
    setUser(null); setMetrics(null); setJobs([]); setApplications([]); setAppliedJobIds(new Set());
    setProfileModalOpen(false); setLogoutConfirmOpen(false); setView('jobs');
  }
  async function saveProfile(profile) {
    const result = await apiRequest('/auth/profile', { method: 'PUT', body: JSON.stringify(profile) });
    localStorage.removeItem(profileSkipKey(result.user.id));
    setUser(result.user); setProfileModalOpen(false); notify('Your profile has been saved.');
  }

  function skipProfileForNow() {
    if (user?.id) localStorage.setItem(profileSkipKey(user.id), 'true');
    setProfileModalOpen(false);
    notify('No problem. You can add your details anytime from your profile icon.');
  }

  async function loadJobs(nextFilters = filters) {
    setBusy(true);
    try {
      const query = new URLSearchParams(recruiter ? { mine: 'true', active: 'false' } : {});
      Object.entries(nextFilters).forEach(([key, value]) => value && query.set(key, value));
      const result = await apiRequest(`/jobs?${query.toString()}`);
      let combinedJobs = result.jobs || [];
      if (!recruiter) {
        try {
          const external = await apiRequest('/jobs/external/apna');
          const apnaJobs = extractApnaRows(external.data).map(normalizeApnaJob)
            .filter((job) =>
              (!nextFilters.title || job.title.toLowerCase().includes(nextFilters.title.toLowerCase())) &&
              (!nextFilters.location || job.location.toLowerCase().includes(nextFilters.location.toLowerCase())) &&
              (!nextFilters.skills || job.skills.toLowerCase().includes(nextFilters.skills.toLowerCase())));
          combinedJobs = [...combinedJobs, ...apnaJobs];
        } catch (externalError) {
          notify(`Apna listings could not be loaded: ${externalError.message}`, 'error');
        }
      }
      setJobs(combinedJobs);
    } catch (error) { notify(error.message, 'error'); }
    finally { setBusy(false); }
  }
  async function loadDashboard() {
    try { setMetrics(await apiRequest(`/dashboard/${recruiter ? 'recruiter' : 'candidate'}`)); }
    catch (error) { notify(error.message, 'error'); }
  }
  async function loadApplications() {
    setBusy(true);
    try {
      const result = await apiRequest('/applications/my');
      const rows = result.applications || [];
      setApplications(rows); setAppliedJobIds(new Set(rows.map((application) => application.job_id)));
    } catch (error) { notify(error.message, 'error'); }
    finally { setBusy(false); }
  }

  useEffect(() => {
    let active = true;
    const token = localStorage.getItem('jobs-portal-token');
    if (!token) {
      localStorage.removeItem('jobs-portal-user');
      setCheckingSession(false);
      return () => { active = false; };
    }
    apiRequest('/auth/me')
      .then((result) => {
        if (!active) return;
        setUser(result.user);
        setView(result.user.role === 'recruiter' ? 'dashboard' : 'jobs');
        setProfileModalOpen(!result.user.profile_completed && !isProfileSkipped(result.user.id));
      })
      .catch(() => {
        if (active) {
          localStorage.removeItem('jobs-portal-token');
          localStorage.removeItem('jobs-portal-user');
          setUser(null);
        }
      })
      .finally(() => { if (active) setCheckingSession(false); });
    return () => { active = false; };
  }, []);

  useEffect(() => {
    if (!user) return;
    if (view === 'jobs') loadJobs();
    if (view === 'dashboard') { loadDashboard(); if (recruiter) loadJobs(); }
    if (view === 'applications') loadApplications();
    // The selected screen determines which backend resource is loaded.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user, view]);

  function updateApplicationReadiness(event) {
    const form = event.currentTarget.form;
    const resume = form?.elements.namedItem('resume')?.files?.[0];
    const tooLarge = Boolean(resume && resume.size > 5 * 1024 * 1024);
    const extension = resume?.name.split('.').pop().toLowerCase();
    const supportedType = Boolean(resume && ['pdf', 'doc', 'docx'].includes(extension));
    setResumeValidationMessage(tooLarge ? 'Resume must be 5 MB or smaller.' : resume && !supportedType ? 'Please choose a PDF, DOC, or DOCX resume.' : '');
    setApplicationReady(Boolean(form?.checkValidity() && resume && supportedType && !tooLarge));
  }

  async function applyToJob(job, event) {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    try {
      await apiRequest(`/applications/job/${job.id}`, { method: 'POST', body: formData });
      setAppliedJobIds((current) => new Set([...current, job.id]));
      setApplicationFormOpen(false); setActiveJob(null);
      notify('Application submitted with your screening answers and resume.');
    } catch (error) { notify(error.message, 'error'); }
  }

  async function downloadResume(application) {
    try {
      const token = localStorage.getItem('jobs-portal-token');
      const response = await fetch(`/api/applications/${application.id}/resume`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!response.ok) {
        const payload = await response.json().catch(() => ({}));
        throw new Error(payload.error || 'Unable to download resume.');
      }
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url; link.download = application.resume_filename || 'candidate-resume';
      document.body.appendChild(link); link.click(); link.remove();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (error) { notify(error.message, 'error'); }
  }
  function openJobForm(job = null) {
    setEditingJob(job);
    setJobFormOpen(true);
  }

  async function createJob(event) {
    event.preventDefault();
    const body = Object.fromEntries(new FormData(event.currentTarget).entries());
    setSavingJob(true);
    try {
      const isEditing = Boolean(editingJob);
      await apiRequest(isEditing ? `/jobs/${editingJob.id}` : '/jobs', {
        method: isEditing ? 'PUT' : 'POST', body: JSON.stringify(body),
      });
      setJobFormOpen(false); setEditingJob(null);
      notify(isEditing ? 'Job updated successfully.' : 'Your role is live.');
      await loadJobs(); await loadDashboard();
    } catch (error) { notify(error.message, 'error'); }
    finally { setSavingJob(false); }
  }

  async function removeJob(job) {
    if (!window.confirm(`Delete “${job.title}” from your listings? This cannot be undone.`)) return;
    try {
      await apiRequest(`/jobs/${job.id}`, { method: 'DELETE' });
      notify('Job deleted successfully.');
      await loadJobs(); await loadDashboard();
    } catch (error) { notify(error.message, 'error'); }
  }
  async function openApplicants(job) {
    setSelectedApplicants(job); setApplicantRows([]);
    try { const result = await apiRequest(`/applications/job/${job.id}`); setApplicantRows(result.applications || []); }
    catch (error) { notify(error.message, 'error'); setSelectedApplicants(null); }
  }
  async function changeStatus(jobId, applicationId, status) {
    try {
      await apiRequest(`/applications/job/${jobId}/${applicationId}`, { method: 'PUT', body: JSON.stringify({ status }) });
      setApplicantRows((rows) => rows.map((row) => row.id === applicationId ? { ...row, status } : row)); notify('Application status updated.');
    } catch (error) { notify(error.message, 'error'); }
  }

  if (checkingSession) return <main className="session-check"><span className="loading-mark" /><p>Checking your session…</p></main>;
  if (!user) return <AuthScreen onAuthenticated={authenticate} />;
  const navItems = recruiter
    ? [{ id: 'dashboard', label: 'Overview', icon: LayoutDashboard }, { id: 'jobs', label: 'My listings', icon: BriefcaseBusiness }]
    : [{ id: 'jobs', label: 'Find a role', icon: Compass }, { id: 'applications', label: 'My applications', icon: FileText }, { id: 'dashboard', label: 'My overview', icon: LayoutDashboard }];

  return <div className="app-shell">
    <aside className="sidebar"><a className="brand" href="#home" onClick={(event) => { event.preventDefault(); setView(recruiter ? 'dashboard' : 'jobs'); }}><span className="brand-mark"><span /><span /><span /></span><span>common<span className="brand-weight">ground</span></span></a>
      <div className="workspace-label">YOUR WORKSPACE</div><nav className="primary-nav" aria-label="Main navigation">{navItems.map(({ id, label, icon: Icon }) => <button key={id} className={`nav-item ${view === id ? 'active' : ''}`} onClick={() => setView(id)}><Icon size={18} strokeWidth={1.8} /><span>{label}</span>{view === id && <span className="nav-dot" />}</button>)}</nav>
      {recruiter && <button className="sidebar-create" onClick={() => openJobForm()}><FilePlus2 size={17} /> Post a role <span>+</span></button>}
      <div className="sidebar-bottom"><div className="help-note"><span className="help-icon"><CircleHelp size={16} /></span><div><strong>Need a hand?</strong><span>We’re here to help.</span></div><ArrowRight size={14} /></div><div className="profile-row"><div className="avatar">{user.name.split(' ').map((part) => part[0]).slice(0, 2).join('').toUpperCase()}</div><div className="profile-copy"><strong>{user.name}</strong><span>{recruiter ? 'Recruiter' : 'Candidate'}</span></div><button className="icon-button signout-button" title="Sign out" aria-label="Sign out" onClick={() => setLogoutConfirmOpen(true)}><LogOut size={17} /></button></div></div>
    </aside>
    <main className="main-area"><header className="topbar"><div className="breadcrumb"><span>Workspace</span><span className="crumb-slash">/</span><strong>{navItems.find((item) => item.id === view)?.label || 'Workspace'}</strong></div><div className="topbar-right"><span className="today-label">{new Intl.DateTimeFormat('en', { weekday: 'short', month: 'short', day: 'numeric' }).format(new Date())}</span><span className="topbar-divider" /><button className="icon-button profile-trigger" title="Edit profile" aria-label="Edit profile" onClick={() => setProfileModalOpen(true)}><UserRound size={19} /></button><button className="icon-button signout-top" title="Log out" aria-label="Log out" onClick={() => setLogoutConfirmOpen(true)}><LogOut size={18} /></button></div></header>
      <div className="content-area">
        {view === 'jobs' && <>
          <section className="page-intro jobs-intro"><div><div className="eyebrow">{recruiter ? 'YOUR TEAM, GROWING' : 'A BETTER KIND OF SEARCH'}</div><h1>{recruiter ? 'Your open roles.' : 'Find your next good thing.'}</h1><p>{recruiter ? 'Keep your openings moving and meet the people behind the applications.' : 'A thoughtful shortlist of opportunities, made for where you want to go.'}</p></div>{recruiter && <button className="button button-green" onClick={() => openJobForm()}><FilePlus2 size={17} /> Post a role</button>}</section>
          <section className="search-panel" aria-label="Search jobs"><form className="search-form" onSubmit={(event) => { event.preventDefault(); loadJobs(filters); }}><label className="search-field"><Search size={19} /><span className="sr-only">Job title or keyword</span><input value={filters.title} onChange={(event) => setFilters({ ...filters, title: event.target.value })} placeholder="Job title or keyword" /></label><span className="search-divider" /><label className="search-field"><MapPin size={19} /><span className="sr-only">Location</span><input value={filters.location} onChange={(event) => setFilters({ ...filters, location: event.target.value })} placeholder="City or remote" /></label><span className="search-divider" /><label className="search-field search-skills"><Filter size={18} /><span className="sr-only">Skills</span><input value={filters.skills} onChange={(event) => setFilters({ ...filters, skills: event.target.value })} placeholder="Skill or specialty" /></label><button className="button button-dark search-submit" type="submit"><Search size={17} /><span>Search</span></button></form><div className="search-caption"><span><span className="live-dot" /> {jobs.length} {jobs.length === 1 ? 'opportunity' : 'opportunities'} in your view</span><span>GOOD WORK. GOOD PEOPLE.</span></div></section>
          <div className="section-heading"><div><span className="eyebrow">THE LATEST OPENINGS</span><h2>{recruiter ? 'Your roles' : 'Roles worth a look'}</h2></div><span className="results-count">{jobs.length.toString().padStart(2, '0')} ROLES</span></div>
          {busy && jobs.length === 0 ? <div className="empty-state"><span className="loading-mark" /><p>Finding the right opportunities…</p></div> : jobs.length ? <section className="job-list">{jobs.map((job, index) => <article className={`job-row ${job.source === 'apna' ? 'job-row-apna' : ''}`} key={job.id}><div className={`company-mark company-${index % 4}`}><Building2 size={21} strokeWidth={1.65} /></div><div className="job-main"><div className="job-title-line"><h3>{job.title}</h3>{job.source === 'apna' ? <span className="apna-tag">APNA</span> : <span className="job-date">POSTED {dateLabel(job.created_at).toUpperCase()}</span>}</div><div className="job-meta"><span><Building2 size={14} />{organizationNameForJob(job)}</span><i /><span><MapPin size={14} />{job.location}</span>{job.salary_range && <><i /><span>{job.salary_range}</span></>}<i /><span><Clock3 size={14} /> Apply by {dateLabel(job.deadline)}</span></div><div className="skill-list">{(job.skills || '').split(/[,;]/).filter(Boolean).slice(0, 4).map((skill) => <span key={skill}>{skill.trim()}</span>)}</div></div><div className="job-action">{recruiter ? <div className="recruiter-job-actions"><button className="text-action" onClick={() => openApplicants(job)}>Applicants <ArrowRight size={16} /></button><button className="icon-button" title={`Edit ${job.title}`} aria-label={`Edit ${job.title}`} onClick={() => openJobForm(job)}><Pencil size={16} /></button><button className="icon-button delete-job-button" title={`Delete ${job.title}`} aria-label={`Delete ${job.title}`} onClick={() => removeJob(job)}><Trash2 size={16} /></button></div> : <button className="icon-button job-open" disabled={job.source === 'apna' && !job.application_url} title={job.source === 'apna' ? (job.application_url ? 'Open this job on Apna' : 'Apna did not provide a public link for this listing.') : `View ${job.title}`} aria-label={job.source === 'apna' ? `Open ${job.title} on Apna` : `View ${job.title}`} onClick={() => { if (job.source === 'apna') { if (job.application_url) window.open(job.application_url, '_blank', 'noopener,noreferrer'); } else { setActiveJob(job); } }}><ArrowRight size={19} /></button>}</div></article>)}</section> : <div className="empty-state"><span className="empty-icon"><Compass size={22} /></span><h3>No roles in this view yet</h3><p>{recruiter ? 'Post a role to start meeting thoughtful, qualified candidates.' : 'Try widening your search or check back soon for new openings.'}</p>{recruiter && <button className="button button-green" onClick={() => openJobForm()}><FilePlus2 size={16} /> Post your first role</button>}</div>}
        </>}
        {view === 'dashboard' && <>
          <section className="page-intro dashboard-intro"><div><div className="eyebrow">{recruiter ? 'RECRUITING, AT A GLANCE' : 'YOUR SEARCH, IN ONE PLACE'}</div><h1>{recruiter ? 'Make room for great.' : 'Your next chapter, unfolding.'}</h1><p>{recruiter ? 'A clear picture of the people and roles moving through your pipeline.' : 'A little progress goes a long way. Here’s where things stand.'}</p></div><span className="intro-stamp"><span>CG</span> COMMON<br />GROUND</span></section>
          <section className="metric-grid">{(recruiter ? [{ label: 'Open roles', value: metrics?.total_job_postings ?? '—', note: 'Your current listings', icon: BriefcaseBusiness, style: 'metric-green' }, { label: 'People reached', value: metrics?.total_applicants ?? '—', note: 'Applications received', icon: UsersRound, style: 'metric-paper' }, { label: 'Shortlisted', value: metrics?.status_breakdown?.Shortlisted ?? 0, note: 'Ready for a closer look', icon: Sparkles, style: 'metric-coral' }] : [{ label: 'Applications sent', value: metrics?.total_applications ?? '—', note: 'Every next step starts somewhere', icon: Send, style: 'metric-green' }, { label: 'In conversation', value: (metrics?.status_breakdown?.Shortlisted || 0) + (metrics?.status_breakdown?.Selected || 0), note: 'Shortlisted or selected', icon: Sparkles, style: 'metric-paper' }, { label: 'Still in the mix', value: metrics?.status_breakdown?.Applied ?? 0, note: 'Waiting to hear back', icon: Clock3, style: 'metric-coral' }]).map(({ label, value, note, icon: Icon, style }) => <article className={`metric-card ${style}`} key={label}><div className="metric-top"><span>{label}</span><Icon size={19} strokeWidth={1.7} /></div><strong>{value}</strong><span className="metric-note">{note}</span><span className="metric-arrow"><ArrowDownRight size={19} /></span></article>)}</section>
          <section className="dashboard-bottom"><div className="dashboard-list-head"><div><span className="eyebrow">{recruiter ? 'KEEP THINGS MOVING' : 'A GOOD PLACE TO START'}</span><h2>{recruiter ? 'Your latest roles' : 'Find a role that fits'}</h2></div><button className="text-action" onClick={() => setView('jobs')}>{recruiter ? 'Manage roles' : 'Explore roles'} <ArrowRight size={16} /></button></div>{recruiter ? jobs.slice(0, 3).map((job) => <div className="compact-job" key={job.id}><div className="company-mark company-1"><Building2 size={18} /></div><div><strong>{job.title}</strong><span>{job.location} · Apply by {dateLabel(job.deadline)}</span></div><button className="icon-button" title="View applicants" aria-label={`View applicants for ${job.title}`} onClick={() => openApplicants(job)}><ArrowRight size={17} /></button></div>) : <div className="browse-callout"><div className="callout-icon"><Compass size={22} /></div><div><strong>There’s a good fit out there.</strong><span>Explore open roles selected for real-world skills and potential.</span></div><button className="button button-dark" onClick={() => setView('jobs')}>Explore roles <ArrowRight size={16} /></button></div>}</section>
        </>}
        {view === 'applications' && <>
          <section className="page-intro"><div><div className="eyebrow">YOUR MOMENTUM</div><h1>Every application is a start.</h1><p>Follow each opportunity from first hello to what comes next.</p></div><div className="application-total"><strong>{applications.length.toString().padStart(2, '0')}</strong><span>APPLICATIONS</span></div></section>
          <div className="section-heading"><div><span className="eyebrow">YOUR ACTIVITY</span><h2>Application tracker</h2></div><span className="results-count">LATEST FIRST</span></div>
          {busy && !applications.length ? <div className="empty-state"><span className="loading-mark" /><p>Gathering your applications…</p></div> : applications.length ? <section className="application-list">{applications.map((application) => <article className="application-row" key={application.id}><div className="company-mark company-2"><Building2 size={21} /></div><div className="application-info"><h3>{application.job?.title || 'Role no longer available'}</h3><span>{application.job?.location || '—'} · Applied {dateLabel(application.applied_at)}</span></div><span className={`status-pill status-${application.status.toLowerCase()}`}>{application.status}</span><button className="icon-button" title="View role" aria-label="View role" disabled={!application.job} onClick={() => setActiveJob(application.job)}><ArrowRight size={18} /></button></article>)}</section> : <div className="empty-state"><span className="empty-icon"><FileText size={22} /></span><h3>Your next step starts here</h3><p>When you apply to a role, it’ll appear here with the latest status.</p><button className="button button-green" onClick={() => setView('jobs')}>Explore open roles <ArrowRight size={16} /></button></div>}
        </>}
      </div><footer className="main-footer"><span>COMMON GROUND <span>©</span> 2026</span><span>GOOD WORK HAPPENS TOGETHER.</span></footer>
    </main>
    {notice && <div className={`toast ${notice.kind}`} role="status"><span className="toast-icon">{notice.kind === 'success' ? <Check size={16} /> : <CircleHelp size={16} />}</span>{notice.message}<button className="icon-button" onClick={() => setNotice(null)} aria-label="Dismiss notification"><X size={16} /></button></div>}
    {activeJob && !applicationFormOpen && <div className="modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) setActiveJob(null); }}><section className="detail-modal" role="dialog" aria-modal="true" aria-labelledby="job-detail-title"><button className="icon-button modal-close" onClick={() => setActiveJob(null)} aria-label="Close"><X size={20} /></button><span className="eyebrow">THE RIGHT NEXT STEP</span><div className="detail-company company-mark company-0"><Building2 size={23} /></div><h2 id="job-detail-title">{activeJob.title}</h2><div className="detail-organization"><Building2 size={16} /><span>Organization</span><strong>{organizationNameForJob(activeJob)}</strong></div><div className="detail-meta"><span><MapPin size={15} />{activeJob.location}</span>{activeJob.salary_range && <span>{activeJob.salary_range}</span>}<span><Clock3 size={15} /> Deadline {dateLabel(activeJob.deadline)}</span>{activeJob.min_experience_years != null && <span>{activeJob.min_experience_years}+ years experience</span>}</div><div className="detail-skills">{(activeJob.skills || '').split(/[,;]/).filter(Boolean).map((skill) => <span key={skill}>{skill.trim()}</span>)}</div><div className="detail-description"><span className="eyebrow">ABOUT THE ROLE</span><p>{activeJob.description}</p></div>{!recruiter && <button className="button button-green detail-apply" disabled={appliedJobIds.has(activeJob.id)} onClick={() => { setApplicationReady(false); setResumeValidationMessage(''); setApplicationFormOpen(true); }}>{appliedJobIds.has(activeJob.id) ? <><Check size={17} /> Application sent</> : <>Apply for this role <ArrowRight size={17} /></>}</button>}</section></div>}
    {activeJob && applicationFormOpen && <div className="modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) setApplicationFormOpen(false); }}><section className="form-modal application-form-modal" role="dialog" aria-modal="true" aria-labelledby="application-form-title"><div className="modal-heading"><div><span className="eyebrow">A LITTLE MORE ABOUT YOU</span><h2 id="application-form-title">Apply for {activeJob.title}</h2><p className="modal-subtitle">Answer these questions and attach your resume before submitting.</p><p className="application-organization"><Building2 size={15} /><strong>Organization:</strong> {organizationNameForJob(activeJob)}</p><p className="application-role-requirements"><strong>Required skills:</strong> {activeJob.skills}{activeJob.min_experience_years != null ? ` · Minimum experience: ${activeJob.min_experience_years} years` : ''}</p></div><button className="icon-button" onClick={() => setApplicationFormOpen(false)} aria-label="Close"><X size={20} /></button></div><form className="job-form" onSubmit={(event) => applyToJob(activeJob, event)} encType="multipart/form-data"><div className="form-two"><label>Years of relevant experience<input name="years_experience" type="number" min="0" max="60" step="0.5" placeholder="e.g. 2.5" onChange={updateApplicationReadiness} required /></label><label>Highest qualification<input name="highest_qualification" placeholder="e.g. B.Tech, MCA, MBA" maxLength="150" onChange={updateApplicationReadiness} required /></label></div><label>Relevant skills <span className="optional">SEPARATE WITH COMMAS</span><textarea name="relevant_skills" rows="3" placeholder="e.g. Python, PySpark, SQL, Databricks" maxLength="3000" onChange={updateApplicationReadiness} required /></label><label>Notice period<input name="notice_period" placeholder="e.g. Immediate, 30 days, 60 days" maxLength="80" onChange={updateApplicationReadiness} required /></label><label>Expected salary <span className="optional">OPTIONAL</span><input name="expected_salary" placeholder="e.g. ₹8–10 LPA" maxLength="120" /></label><label>Why are you suitable for this role?<textarea name="why_suitable" rows="4" placeholder="Briefly explain how your experience and skills match this role…" maxLength="5000" onChange={updateApplicationReadiness} required /></label><label className="resume-upload-label">Resume <span className="required-note">REQUIRED · PDF, DOC OR DOCX · MAX 5 MB</span><input name="resume" type="file" accept=".pdf,.doc,.docx,application/pdf,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document" onChange={updateApplicationReadiness} required /></label>{resumeValidationMessage && <div className="form-error" role="alert">{resumeValidationMessage}</div>}<div className="application-form-note">Your answers and resume will be shared with the recruiter for this job application. Skill matching is an indicative aid, not an automatic selection decision.</div><div className="modal-actions"><button type="button" className="button button-quiet" onClick={() => setApplicationFormOpen(false)}>Back</button><button type="submit" className="button button-green" disabled={!applicationReady}><Send size={16} /> Submit application</button></div></form></section></div>}
    {jobFormOpen && <div className="modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) { setJobFormOpen(false); setEditingJob(null); } }}><section className="form-modal" role="dialog" aria-modal="true" aria-labelledby="new-role-title"><div className="modal-heading"><div><span className="eyebrow">{editingJob ? 'KEEP YOUR LISTING CURRENT' : 'MAKE A GOOD MATCH'}</span><h2 id="new-role-title">{editingJob ? 'Edit role' : 'Post a role'}</h2></div><button className="icon-button" onClick={() => { setJobFormOpen(false); setEditingJob(null); }} aria-label="Close"><X size={20} /></button></div><form className="job-form" onSubmit={createJob}><label>Role title<input name="title" defaultValue={editingJob?.title || ''} placeholder="e.g. Product Designer" required maxLength={150} /></label><div className="form-two"><label>Location<input name="location" defaultValue={editingJob?.location || ''} placeholder="City or remote" required maxLength={120} /></label><label>Salary range <span className="optional">OPTIONAL</span><input name="salary_range" defaultValue={editingJob?.salary_range || ''} placeholder="e.g. $90k–$115k" /></label></div><label>Skills <span className="optional">SEPARATE WITH COMMAS</span><input name="skills" defaultValue={editingJob?.skills || ''} placeholder="Research, Figma, prototyping" required /></label><label>Minimum experience in years <span className="optional">OPTIONAL</span><input name="min_experience_years" type="number" min="0" max="60" step="0.5" defaultValue={editingJob?.min_experience_years ?? ''} placeholder="e.g. 2" /></label><label>Application deadline<input name="deadline" type="datetime-local" defaultValue={editingJob?.deadline ? String(editingJob.deadline).slice(0, 16) : ''} required /></label><label>Role description<textarea name="description" defaultValue={editingJob?.description || ''} placeholder="What will this person make possible?" rows="5" required /></label><div className="modal-actions"><button type="button" className="button button-quiet" onClick={() => { setJobFormOpen(false); setEditingJob(null); }}>Cancel</button><button type="submit" className="button button-green" disabled={savingJob}>{savingJob ? 'Saving…' : editingJob ? <><Pencil size={16} /> Save changes</> : <><FilePlus2 size={17} /> Publish role</>}</button></div></form></section></div>}
    {selectedApplicants && <div className="modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) setSelectedApplicants(null); }}><section className="form-modal applicants-modal" role="dialog" aria-modal="true" aria-labelledby="applicants-title"><div className="modal-heading"><div><span className="eyebrow">PEOPLE, NOT PROFILES</span><h2 id="applicants-title">Applicants</h2><p className="modal-subtitle">{selectedApplicants.title}</p></div><button className="icon-button" onClick={() => setSelectedApplicants(null)} aria-label="Close"><X size={20} /></button></div>{applicantRows.length ? <div className="applicant-list">{applicantRows.map((application) => <article className="applicant-card" key={application.id}><div className="applicant-row"><div className="avatar applicant-avatar">{(application.candidate?.name || `#${application.candidate_id}`).split(' ').map((part) => part[0]).slice(0, 2).join('').toUpperCase()}</div><div className="applicant-info"><strong>{application.candidate?.name || `Candidate #${application.candidate_id}`}</strong><span>{application.candidate?.email} · Applied {dateLabel(application.applied_at)}</span></div><div className="status-select-wrap"><select aria-label={`Status for ${application.candidate?.name || 'candidate'}`} value={application.status} onChange={(event) => changeStatus(selectedApplicants.id, application.id, event.target.value)}><option>Applied</option><option>Shortlisted</option><option>Selected</option><option>Rejected</option></select><ChevronDown size={14} /></div></div><div className="applicant-screening"><div className="screening-heading"><strong>Candidate responses</strong><span className="match-score">{application.skills_match_score ?? 0}% skill match</span></div><div className="screening-grid"><div><span>Experience</span><strong>{application.years_experience} years</strong></div><div><span>Qualification</span><strong>{application.highest_qualification || '—'}</strong></div><div><span>Notice period</span><strong>{application.notice_period || '—'}</strong></div><div><span>Expected salary</span><strong>{application.expected_salary || 'Not provided'}</strong></div><div><span>Minimum experience</span><strong>{application.minimum_experience_years == null ? 'Not specified' : `${application.minimum_experience_years}+ years · ${application.experience_requirement_met ? 'Met' : 'Below requirement'}`}</strong></div></div><div className="screening-answer"><span>Relevant skills</span><p>{application.relevant_skills || '—'}</p></div><div className="screening-answer"><span>Why they are suitable</span><p>{application.why_suitable || '—'}</p></div><div className="skill-match-details"><div><span>Matched skills</span><div className="match-chip-list">{application.matched_skills?.length ? application.matched_skills.map((skill) => <span className="matched-chip" key={skill}>{skill}</span>) : <em>No exact skill matches found</em>}</div></div><div><span>Missing listed skills</span><div className="match-chip-list">{application.missing_skills?.length ? application.missing_skills.map((skill) => <span className="missing-chip" key={skill}>{skill}</span>) : <em>None</em>}</div></div></div><div className="resume-download-row"><div><FileText size={17} /><span>{application.resume_filename || 'Resume not available'}</span></div><button type="button" className="button button-quiet" disabled={!application.resume_available} onClick={() => downloadResume(application)}><Download size={15} /> Download resume</button></div></div></article>)}</div> : <div className="empty-state applicants-empty"><span className="empty-icon"><UsersRound size={22} /></span><h3>No applications yet</h3><p>When someone applies, they’ll show up here.</p></div>}<div className="modal-actions"><button className="button button-quiet" onClick={() => setSelectedApplicants(null)}>Close</button></div></section></div>}
    {profileModalOpen && <ProfileModal key={`${user.id}-${profileModalOpen}`} user={user} required={!user.profile_completed && !isProfileSkipped(user.id)} onClose={() => setProfileModalOpen(false)} onSave={saveProfile} onSkip={skipProfileForNow} />}
    {logoutConfirmOpen && <div className="modal-backdrop"><section className="form-modal confirm-modal" role="dialog" aria-modal="true" aria-labelledby="logout-title"><div className="modal-heading"><div><span className="eyebrow">END YOUR SESSION</span><h2 id="logout-title">Log out?</h2><p className="modal-subtitle">You’ll need to sign in again to access your account. This will end your active sessions.</p></div></div><div className="modal-actions"><button className="button button-quiet" onClick={() => setLogoutConfirmOpen(false)}>Cancel</button><button className="button button-green" onClick={signOut}><LogOut size={16} /> Log out</button></div></section></div>}
  </div>;
}

export default App;