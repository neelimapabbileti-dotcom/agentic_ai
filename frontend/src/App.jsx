import { useEffect, useState } from "react";
import { Link, Navigate, Outlet, Route, Routes, useLocation, useNavigate, useParams } from "react-router-dom";
import {
  Activity, ArrowRight, ArrowUpRight, BadgeCheck, BarChart3, BookOpenCheck,
  Check, ChevronDown, CircleHelp, Clock3, FileSearch, FileText, Fingerprint, Globe2, LayoutDashboard,
  Link2, LockKeyhole, LogOut, Menu, MessageSquareText, Radar, Search, Shield, ShieldAlert,
  ShieldCheck, Sparkles, Trash2, TriangleAlert, Users, X,
} from "lucide-react";
import {
  Area, AreaChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { analyze, deleteReport, getAgents, getHealth, getHistory, getReport, getStats, login, register } from "./services/api";

const agentList = [
  ["Content Analysis", "Extracts claims, entities, dates, and potentially misleading language.", FileSearch],
  ["URL Analysis", "Reviews URL structure and, when configured, reputation signals.", Globe2],
  ["Phishing Detection", "Looks for impersonation, credential traps, and payment-pressure cues.", Fingerprint],
  ["Fact Checking", "Looks for corroboration; reports when credible evidence is unavailable.", BookOpenCheck],
  ["Risk Assessment", "Combines findings and explicitly preserves uncertainty.", ShieldAlert],
  ["Report Generation", "Presents findings, evidence status, and safer next steps.", FileText],
];
const workflow = ["Your input", "Orchestrator", "Specialist agents", "Evidence review", "Risk assessment", "Clear report"];
const demoStats = { total: 0, high_risk: 0, medium_risk: 0, low_risk: 0, needs_evidence: 0, recent: [] };
const fmtDate = (value) => value ? new Date(value).toLocaleDateString(undefined, { month: "short", day: "numeric" }) : "—";

function App() {
  const [user, setUser] = useState(() => {
    try { return JSON.parse(localStorage.getItem("verity_user") || "null"); } catch { return null; }
  });
  const signOut = () => {
    localStorage.removeItem("verity_token");
    localStorage.removeItem("verity_user");
    setUser(null);
  };
  const setSession = (session) => {
    localStorage.setItem("verity_token", session.access_token);
    localStorage.setItem("verity_user", JSON.stringify(session.user));
    setUser(session.user);
  };
  return (
    <Routes>
      <Route path="/" element={user ? <Navigate to="/dashboard" replace /> : <Landing />} />
      <Route path="/login" element={user ? <Navigate to="/dashboard" replace /> : <AuthPage onAuth={setSession} />} />
      <Route path="/register" element={user ? <Navigate to="/dashboard" replace /> : <AuthPage onAuth={setSession} register />} />
      <Route element={user ? <AppShell user={user} signOut={signOut} /> : <Navigate to="/login" replace />}>
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/verify" element={<VerifyPage />} />
        <Route path="/verify-url" element={<VerifyPage urlMode />} />
        <Route path="/agents" element={<AgentsPage />} />
        <Route path="/reports/:id" element={<ReportPage />} />
        <Route path="/history" element={<HistoryPage />} />
        <Route path="/about" element={<AboutPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

function Brand({ compact = false }) {
  return <Link to="/" className="brand"><span className="brand-mark"><ShieldCheck size={20} /></span>{!compact && <span>verity<span className="brand-ai">.ai</span></span>}</Link>;
}

function Landing() {
  return (
    <main className="landing">
      <header className="public-nav wrap">
        <Brand />
        <nav><a href="#how">How it works</a><a href="#agents">AI agents</a><Link to="/about">About</Link></nav>
        <div className="nav-actions"><Link className="button button-quiet" to="/login">Log in</Link><Link className="button button-primary" to="/register">Get started <ArrowRight size={16} /></Link></div>
      </header>
      <section className="hero wrap">
        <div className="hero-copy">
          <div className="eyebrow"><span className="pulse-dot" /> Evidence-aware content intelligence</div>
          <h1>Trust what you<br />read. <span>Verify first.</span></h1>
          <p>Coordinate focused AI agents to examine suspicious content and links. See what was found, what was not verified, and what to do next.</p>
          <div className="hero-actions"><Link className="button button-primary button-large" to="/register">Start verifying <ArrowRight size={17} /></Link><a className="button button-outline button-large" href="#how"><Activity size={17} /> Explore the workflow</a></div>
          <div className="hero-note"><Shield size={15} /> No certainty theater. Evidence and limits are always visible.</div>
        </div>
        <div className="hero-visual">
          <div className="orbit orbit-one" /><div className="orbit orbit-two" />
          <div className="hero-glow" />
          <div className="scan-card glass-card">
            <div className="scan-top"><span className="scan-icon"><Radar size={19} /></span><span>LIVE ANALYSIS PREVIEW</span><span className="scan-state">DEMO</span></div>
            <div className="scan-title">A coordinated view of digital trust</div>
            <div className="scan-input"><Search size={16} /><span>Content, a claim, or a URL...</span><span className="keycap">↵</span></div>
            <div className="scan-progress"><span /></div>
            <div className="scan-agents">{agentList.map(([name], i) => <div className="scan-agent" key={name}><span className={`agent-mini mini-${i}`}><Check size={12} /></span><span>{name}</span><span className="agent-live">READY</span></div>)}</div>
            <div className="scan-footer"><span><span className="pulse-dot" /> Agents standing by</span><span>6 specialists</span></div>
          </div>
          <div className="float-chip chip-a"><ShieldCheck size={15} /> Evidence first</div><div className="float-chip chip-b"><Sparkles size={15} /> Multi-agent review</div>
        </div>
      </section>
      <section className="trust-row wrap"><span>BUILT FOR CAUTIOUS CURIOSITY</span><div><LockKeyhole size={15} /> Private history</div><div><BadgeCheck size={15} /> Transparent findings</div><div><CircleHelp size={15} /> Uncertainty-aware</div></section>
      <section className="section wrap" id="how">
        <div className="section-heading"><span className="eyebrow">HOW IT WORKS</span><h2>Six perspectives. <span>One clear picture.</span></h2><p>Each specialist reviews a different risk dimension. The orchestrator brings the results together without pretending uncertainty is certainty.</p></div>
        <div className="agent-grid" id="agents">{agentList.map(([name, text, Icon], i) => <article className="agent-card" key={name}><div className={`agent-icon icon-${i}`}><Icon size={20} /></div><div className="agent-number">0{i + 1}</div><h3>{name}</h3><p>{text}</p></article>)}</div>
      </section>
      <section className="section workflow-section" id="workflow"><div className="wrap">
        <div className="section-heading"><span className="eyebrow">ORCHESTRATED, NOT OVERSTATED</span><h2>A workflow you can <span>follow.</span></h2><p>Every report distinguishes analysis signals from independently verified evidence.</p></div>
        <div className="workflow">{workflow.map((step, i) => <div className="workflow-step" key={step}><div className={`workflow-node ${i === 1 ? "node-highlight" : ""}`}>{i === 0 ? <MessageSquareText size={18} /> : i === 1 ? <Sparkles size={18} /> : i === 2 ? <Users size={18} /> : i === 3 ? <Search size={18} /> : i === 4 ? <ShieldAlert size={18} /> : <FileText size={18} />}</div><span>{step}</span>{i < workflow.length - 1 && <ArrowRight className="workflow-arrow" size={16} />}</div>)}</div>
      </div></section>
      <section className="cta wrap"><div><span className="eyebrow">A MORE THOUGHTFUL FIRST CHECK</span><h2>Start with a question.<br /><span>Leave with context.</span></h2><p>Try the dashboard with a personal account. Demo analysis is clearly labeled, and no demo evidence is fabricated.</p></div><Link className="button button-primary button-large" to="/register">Create your account <ArrowRight size={17} /></Link></section>
      <footer className="footer wrap"><Brand /><span>© {new Date().getFullYear()} Verity AI. A decision-support tool, not a guarantee of truth.</span><Link to="/about">About this project</Link></footer>
    </main>
  );
}

function AuthPage({ register: isRegister, onAuth }) {
  const navigate = useNavigate();
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const submit = async (event) => {
    event.preventDefault(); setBusy(true); setError("");
    try {
      const session = isRegister ? await register(form.email, form.password, form.name) : await login(form.email, form.password);
      onAuth(session); navigate("/dashboard");
    } catch (e) { setError(e.response?.data?.detail || "Could not connect to the API. Start the FastAPI server and try again."); }
    finally { setBusy(false); }
  };
  return <main className="auth-page"><div className="auth-side"><Brand /><div className="auth-message"><div className="eyebrow"><span className="pulse-dot" /> DIGITAL TRUST, CLEARLY EXPLAINED</div><h1>Look closer.<br /><span>Know the limits.</span></h1><p>Evidence-aware verification for a world full of claims, links, and uncertainty.</p><div className="auth-bullet"><ShieldCheck size={17} /> Your reports stay private to your account</div></div><div className="auth-foot">Verity AI · Independent analysis, human judgment.</div></div>
    <div className="auth-panel"><div className="auth-form-wrap"><Link to="/" className="back-link">← Back to home</Link><div className="auth-form-title"><span className="eyebrow">{isRegister ? "GET STARTED" : "WELCOME BACK"}</span><h2>{isRegister ? "Create your account" : "Sign in to Verity"}</h2><p>{isRegister ? "Your personal workspace for thoughtful verification." : "Pick up where your verification work left off."}</p></div>
      <form onSubmit={submit} className="form-stack">
        {isRegister && <label>Full name<input required autoComplete="name" maxLength="100" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Alex Morgan" /></label>}
        <label>Email address<input required type="email" autoComplete="email" maxLength="254" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} placeholder="you@example.com" /></label>
        <label>Password<input required type="password" autoComplete={isRegister ? "new-password" : "current-password"} minLength={8} maxLength={128} value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} placeholder="At least 8 characters" /></label>
        {error && <div className="error-box"><TriangleAlert size={16} />{error}</div>}
        <button className="button button-primary button-full" disabled={busy}>{busy ? "One moment..." : isRegister ? "Create account" : "Sign in"} <ArrowRight size={16} /></button>
      </form><div className="auth-switch">{isRegister ? "Already have an account?" : "New to Verity?"} <Link to={isRegister ? "/login" : "/register"}>{isRegister ? "Sign in" : "Create account"}</Link></div>
      <p className="privacy-note"><LockKeyhole size={14} /> Passwords are securely hashed on the server. Use a unique password.</p>
    </div></div>
  </main>;
}

const navItems = [
  ["Workspace", [["Overview", "/dashboard", LayoutDashboard], ["Verify content", "/verify", FileSearch], ["Check a URL", "/verify-url", Link2]]],
  ["Insights", [["AI agents", "/agents", Sparkles], ["History", "/history", Clock3], ["About project", "/about", CircleHelp]]],
];

function AppShell({ user, signOut }) {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [databaseStatus, setDatabaseStatus] = useState("checking");
  const location = useLocation();
  useEffect(() => { getHealth().then((data) => setDatabaseStatus(data.database_connected ? "mongodb" : "demo")).catch(() => setDatabaseStatus("offline")); }, []);
  const titles = { "/dashboard": "Overview", "/verify": "Content verification", "/verify-url": "URL verification", "/agents": "AI agent system", "/history": "Verification history", "/about": "About Verity" };
  const currentTitle = location.pathname.startsWith("/reports/") ? "Verification report" : titles[location.pathname] || "Workspace";
  return <div className="app-layout">
    <aside className={`sidebar ${mobileOpen ? "sidebar-open" : ""}`}><div className="sidebar-brand"><Brand /><button className="icon-button mobile-close" onClick={() => setMobileOpen(false)} aria-label="Close menu"><X size={18} /></button></div>
      <div className="workspace-switch"><span className="workspace-avatar">{(user.name || user.email || "U").slice(0, 1).toUpperCase()}</span><span><b>Personal workspace</b><small>Free plan</small></span><ChevronDown size={15} /></div>
      {navItems.map(([group, items]) => <div className="nav-group" key={group}><span className="nav-label">{group}</span>{items.map(([label, path, Icon]) => <Link onClick={() => setMobileOpen(false)} className={`side-link ${location.pathname === path ? "side-active" : ""}`} to={path} key={path}><Icon size={17} /><span>{label}</span>{path === "/verify" && <span className="new-indicator">NEW</span>}</Link>)}</div>)}
      <div className="sidebar-bottom"><div className="sidebar-tip"><div><Sparkles size={15} /><span>Evidence over instinct</span></div><p>See what was actually checked — and what still needs human review.</p><Link to="/about">How we work <ArrowRight size={13} /></Link></div><button className="profile-button" onClick={signOut}><span className="profile-avatar">{(user.name || user.email || "U").slice(0, 1).toUpperCase()}</span><span className="profile-info"><b>{user.name || "Your account"}</b><small>{user.email}</small></span><LogOut size={16} /></button></div>
    </aside>
    {mobileOpen && <button className="sidebar-scrim" onClick={() => setMobileOpen(false)} aria-label="Close navigation" />}
    <main className="main-area"><header className="topbar"><button className="icon-button mobile-menu" onClick={() => setMobileOpen(true)} aria-label="Open menu"><Menu size={19} /></button><div className="breadcrumb"><span>Workspace</span><span>/</span><b>{currentTitle}</b></div><div className="topbar-right"><span className={`mode-pill db-status-${databaseStatus}`} title="Database status"><span className="pulse-dot" />{databaseStatus === "mongodb" ? "MongoDB connected" : databaseStatus === "offline" ? "API offline" : databaseStatus === "checking" ? "Checking storage" : "Demo storage"}</span><span className="topbar-avatar">{(user.name || user.email || "U").slice(0, 1).toUpperCase()}</span></div></header><div className="page-content"><Outlet /></div></main>
  </div>;
}

function PageHeading({ eyebrow, title, description, action }) {
  return <div className="page-heading"><div><span className="eyebrow">{eyebrow}</span><h1>{title}</h1><p>{description}</p></div>{action}</div>;
}

function Dashboard() {
  const [stats, setStats] = useState(demoStats);
  const [error, setError] = useState("");
  useEffect(() => { getStats().then(setStats).catch(() => setError("Could not load dashboard data. Check that the API is running.")); }, []);
  const chartData = stats.chart || [];
  const riskData = [
    { name: "Low risk", value: stats.low_risk || 0, color: "#44d6b3" },
    { name: "Medium", value: stats.medium_risk || 0, color: "#f4b860" },
    { name: "High risk", value: stats.high_risk || 0, color: "#ff7186" },
    { name: "Needs evidence", value: stats.needs_evidence || 0, color: "#8589ff" },
  ].filter((item) => item.value > 0);
  return <div className="page-wrap">
    <PageHeading eyebrow="YOUR TRUST WORKSPACE" title="Good to see you." description="A clear view of your recent checks and risk signals." action={<Link className="button button-primary" to="/verify"><FileSearch size={16} /> New verification</Link>} />
    {error && <div className="inline-notice"><TriangleAlert size={16} />{error}</div>}
    <div className="dashboard-banner"><div className="banner-orb"><Radar size={22} /></div><div><span>YOUR VERIFICATION WORKSPACE</span><h2>Check first. Share with confidence.</h2><p>Analyze a claim or link and get transparent findings, not a false promise of certainty.</p></div><div className="banner-actions"><Link className="button button-light" to="/verify">Analyze content <ArrowRight size={15} /></Link><Link className="banner-link" to="/verify-url">Check a URL <ArrowRight size={14} /></Link></div><div className="banner-art"><div /><div /><div /></div></div>
    <div className="metric-grid">
      <MetricCard title="Total verifications" value={stats.total} icon={FileSearch} tone="blue" note="Checks in your workspace" />
      <MetricCard title="High-risk signals" value={stats.high_risk} icon={ShieldAlert} tone="rose" note="Review before taking action" />
      <MetricCard title="Medium-risk signals" value={stats.medium_risk} icon={TriangleAlert} tone="amber" note="More context may help" />
      <MetricCard title="Needs more evidence" value={stats.needs_evidence} icon={CircleHelp} tone="violet" note="Not enough to conclude" />
    </div>
    <div className="dashboard-columns">
      <section className="panel chart-panel"><div className="panel-heading"><div><h3>Verification activity</h3><p>Your recent analysis volume</p></div><span className="chart-period">Last 7 days</span></div>
        {chartData.length ? <ResponsiveContainer width="100%" height={220}><AreaChart data={chartData}><defs><linearGradient id="activityFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#52a7ff" stopOpacity={0.3} /><stop offset="95%" stopColor="#52a7ff" stopOpacity={0} /></linearGradient></defs><CartesianGrid stroke="#202c40" vertical={false} /><XAxis dataKey="day" tickLine={false} axisLine={false} tick={{ fill: "#8290a7", fontSize: 11 }} /><YAxis allowDecimals={false} tickLine={false} axisLine={false} tick={{ fill: "#8290a7", fontSize: 11 }} /><Tooltip contentStyle={{ background: "#111c2c", border: "1px solid #25334a", borderRadius: 12, color: "#f2f6ff" }} /><Area type="monotone" dataKey="count" stroke="#52a7ff" strokeWidth={2} fill="url(#activityFill)" /></AreaChart></ResponsiveContainer> : <div className="empty-chart"><BarChart3 size={28} /><span>Your activity appears here after your first check.</span><Link to="/verify">Run a verification <ArrowRight size={14} /></Link></div>}
      </section>
      <section className="panel distribution-panel"><div className="panel-heading"><div><h3>Risk distribution</h3><p>Results across your checks</p></div></div>
        {riskData.length ? <div className="donut-wrap"><ResponsiveContainer width="100%" height={180}><PieChart><Pie data={riskData} dataKey="value" nameKey="name" innerRadius={55} outerRadius={76} paddingAngle={4} stroke="none">{riskData.map((item) => <Cell key={item.name} fill={item.color} />)}</Pie><Tooltip contentStyle={{ background: "#111c2c", border: "1px solid #25334a", borderRadius: 12, color: "#f2f6ff" }} /></PieChart></ResponsiveContainer><div className="donut-center"><b>{stats.total}</b><span>total</span></div></div> : <div className="empty-donut"><div><Shield size={22} /></div><span>Results will populate as you verify.</span></div>}
        <div className="legend">{(riskData.length ? riskData : [{ name: "No results yet", color: "#536178", value: 0 }]).map((item) => <span key={item.name}><i style={{ background: item.color }} />{item.name}<b>{item.value}</b></span>)}</div>
      </section>
    </div>
    <section className="panel table-panel"><div className="panel-heading"><div><h3>Recent verifications</h3><p>Your latest checks and their reported outcomes</p></div><Link className="text-link" to="/history">View history <ArrowRight size={14} /></Link></div>
      {stats.recent?.length ? <VerificationTable reports={stats.recent} /> : <div className="empty-table"><div className="empty-icon"><FileSearch size={20} /></div><div><b>No verifications yet</b><span>Run your first content or URL check to see it here.</span></div><Link className="button button-outline" to="/verify">Start a check <ArrowRight size={14} /></Link></div>}
    </section>
  </div>;
}

function MetricCard({ title, value, icon: Icon, tone, note }) {
  return <article className="metric-card"><div className={`metric-icon metric-${tone}`}><Icon size={18} /></div><span className="metric-label">{title}</span><b className="metric-value">{value}</b><span className="metric-note">{note}</span></article>;
}

function RiskBadge({ risk }) {
  const label = (risk || "NEEDS MORE EVIDENCE").replaceAll("_", " ");
  const cls = label.toLowerCase().replaceAll(" ", "-");
  return <span className={`risk-badge risk-${cls}`}><i />{label}</span>;
}

function VerificationTable({ reports, onDelete }) {
  return <div className="table-scroll"><table><thead><tr><th>INPUT</th><th>TYPE</th><th>OUTCOME</th><th>DATE</th><th></th></tr></thead><tbody>{reports.map((r) => <tr key={r.id}><td><Link className="table-title" to={`/reports/${r.id}`}>{(r.input || "").slice(0, 70) || "Untitled verification"}</Link><span className="table-subtitle">{r.id}</span></td><td><span className="type-label">{r.type === "url" ? <Globe2 size={14} /> : <FileText size={14} />}{r.type === "url" ? "URL" : "Content"}</span></td><td><RiskBadge risk={r.risk_level} /></td><td className="date-cell">{fmtDate(r.created_at)}</td><td>{onDelete && <button className="icon-button delete-button" onClick={() => onDelete(r.id)} aria-label="Delete report"><Trash2 size={15} /></button>}</td></tr>)}</tbody></table></div>;
}

function VerifyPage({ urlMode = false }) {
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();
  const submit = async (e) => {
    e.preventDefault(); setError("");
    if (!input.trim()) { setError("Enter something to analyze first."); return; }
    setBusy(true);
    try { const report = await analyze(urlMode ? "url" : "content", input.trim()); navigate(`/reports/${report.id}`); }
    catch (err) { setError(err.response?.data?.detail || "Analysis failed. Confirm the API is running and try again."); }
    finally { setBusy(false); }
  };
  return <div className="page-wrap narrow-page"><PageHeading eyebrow={urlMode ? "LINK SAFETY REVIEW" : "CONTENT REVIEW"} title={urlMode ? "Check a URL" : "Verify content"} description={urlMode ? "Review a link's structure and configured reputation signals without visiting the submitted site." : "Paste a claim, message, or article excerpt to inspect risk signals and evidence gaps."} />
    <div className="notice-card"><Shield size={17} /><div><b>Decision support, not a guarantee</b><span>Signals can be incomplete or wrong. Confirm important decisions using reliable, independent sources.</span></div></div>
    <form className="panel verify-form" onSubmit={submit}><label htmlFor="verify-input">{urlMode ? "URL to inspect" : "Content to analyze"}<span>{urlMode ? "We do not open or crawl submitted websites." : "Avoid pasting sensitive personal information."}</span></label>
      {urlMode ? <input id="verify-input" className="verify-url-input" type="url" maxLength={2048} value={input} onChange={(e) => setInput(e.target.value)} placeholder="https://example.com/page" required /> : <textarea id="verify-input" maxLength={10000} rows={9} value={input} onChange={(e) => setInput(e.target.value)} placeholder="Paste text you'd like to examine. For example, an unexpected message, a public claim, or a suspicious offer..." required />}
      <div className="form-meta"><span>{input.length.toLocaleString()} / {urlMode ? "2,048" : "10,000"} characters</span><span><LockKeyhole size={13} /> Private to your account</span></div>
      {error && <div className="error-box"><TriangleAlert size={16} />{error}</div>}
      <div className="verify-submit"><span><Sparkles size={15} /> Six-agent workflow · Evidence-aware</span><button className="button button-primary" disabled={busy || !input.trim()}>{busy ? <><span className="spinner" /> Analyzing...</> : <>Start analysis <ArrowRight size={16} /></>}</button></div>
    </form>
    <div className="input-switch"><span>Want to check a {urlMode ? "message or claim instead" : "link instead"}?</span><Link to={urlMode ? "/verify" : "/verify-url"}>{urlMode ? "Analyze content" : "Check a URL"} <ArrowRight size={14} /></Link></div>
    <div className="how-process"><b>What happens next</b><div>{["Specialist agents inspect your input", "Evidence status is evaluated", "You get findings and safer next steps"].map((item, i) => <span key={item}><i>{i + 1}</i>{item}</span>)}</div></div>
  </div>;
}

function ReportPage() {
  const { id } = useParams();
  const [report, setReport] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => { setReport(null); getReport(id).then(setReport).catch((e) => setError(e.response?.data?.detail || "Could not load this report.")); }, [id]);
  if (error) return <div className="page-wrap"><PageHeading eyebrow="VERIFICATION REPORT" title="Report unavailable" description={error} /><Link className="button button-outline" to="/history">Back to history</Link></div>;
  if (!report) return <div className="page-wrap"><div className="loading-card"><span className="spinner" /> Loading report...</div></div>;
  return <div className="page-wrap report-page"><Link to="/history" className="back-link">← All verifications</Link><PageHeading eyebrow="VERIFICATION REPORT" title="Findings & context" description={`Created ${new Date(report.created_at).toLocaleString()} · ${report.type === "url" ? "URL review" : "Content review"}`} />
    <section className={`report-summary risk-border-${report.risk_level?.toLowerCase().replaceAll("_", "-")}`}><div className="summary-main"><span className="eyebrow">OVERALL ASSESSMENT</span><RiskBadge risk={report.risk_level} /><h2>{report.explanation}</h2><p>{report.confidence != null ? `Analysis confidence: ${Math.round(report.confidence * 100)}% · ` : ""}{report.demo_mode ? "Demo mode: signals are heuristic and no live fact-check source was used." : "Interpret this assessment alongside the evidence below."}</p></div><div className="confidence-box"><div className="confidence-ring" style={{ "--confidence": `${Math.round((report.confidence || 0) * 100)}%` }}><b>{report.confidence == null ? "—" : `${Math.round(report.confidence * 100)}%`}</b></div><span>Analysis confidence</span><small>Not a probability of truth</small></div></section>
    <section className="panel report-input"><div className="panel-heading"><div><h3>Submitted {report.type === "url" ? "URL" : "content"}</h3><p>Input examined by the agent workflow</p></div><span className="type-label">{report.type === "url" ? <Globe2 size={14} /> : <FileText size={14} />}{report.type}</span></div><div className="report-quote">{report.input}</div></section>
    <div className="report-columns"><section className="panel findings-panel"><div className="panel-heading"><div><h3>Agent findings</h3><p>Individual outputs from the coordinated review</p></div><span className="subtle-count">{report.findings?.length || 0} agents</span></div><div className="findings-list">{report.findings?.map((f, i) => <article className="finding" key={`${f.agent}-${i}`}><div className="finding-head"><span className={`agent-icon icon-${i % 6}`}>{(() => { const Icon = agentList[i % 6][2]; return <Icon size={17} />; })()}</span><div><b>{f.agent}</b><span>{f.status || "Analysis complete"}</span></div><span className={`finding-marker ${f.level || "neutral"}`}>{f.level || "info"}</span></div><p>{f.summary}</p></article>)}</div></section>
      <aside className="report-side"><section className="panel"><div className="panel-heading"><div><h3>Evidence & sources</h3><p>References actually consulted</p></div></div>{report.evidence?.length ? <div className="evidence-list">{report.evidence.map((e, i) => <a key={i} href={e.url} target="_blank" rel="noreferrer"><BadgeCheck size={15} /><span><b>{e.title}</b><small>{e.source}</small></span><ArrowUpRight size={14} /></a>)}</div> : <div className="no-evidence"><CircleHelp size={17} /><span>No independent fact-check sources were available for this analysis. No references have been invented.</span></div>}</section>
        <section className="panel next-steps"><div className="panel-heading"><div><h3>Safer next steps</h3><p>Practical guidance for this result</p></div></div><ul>{(report.next_steps || []).map((s, i) => <li key={i}><Check size={14} />{s}</li>)}</ul></section></aside>
    </div>

  </div>;
}

function HistoryPage() {
  const [reports, setReports] = useState([]);
  const [error, setError] = useState("");
  const load = () => getHistory().then(setReports).catch(() => setError("Could not load history. Check the API connection."));
  useEffect(() => { load(); }, []);
  const remove = async (id) => {
    if (!window.confirm("Delete this verification report? This cannot be undone.")) return;
    try { await deleteReport(id); setReports((items) => items.filter((item) => item.id !== id)); }
    catch { setError("Could not delete report. Please try again."); }
  };
  return <div className="page-wrap"><PageHeading eyebrow="YOUR PRIVATE RECORD" title="Verification history" description="Review previous checks and revisit the findings in each report." action={<Link className="button button-primary" to="/verify"><FileSearch size={16} /> New check</Link>} />
    {error && <div className="inline-notice"><TriangleAlert size={16} />{error}</div>}
    <section className="panel table-panel history-panel"><div className="panel-heading"><div><h3>All verifications</h3><p>{reports.length} {reports.length === 1 ? "report" : "reports"} in your workspace</p></div><span className="table-filter"><Activity size={14} /> All outcomes</span></div>
      {reports.length ? <VerificationTable reports={reports} onDelete={remove} /> : <div className="empty-table"><div className="empty-icon"><Clock3 size={20} /></div><div><b>Your history is empty</b><span>Reports are saved here after you complete a verification.</span></div><Link className="button button-outline" to="/verify">Start a check <ArrowRight size={14} /></Link></div>}
    </section>
    <div className="history-privacy"><LockKeyhole size={15} /> Only your account can access its verification history and reports.</div>
  </div>;
}

function AgentsPage() {
  const [agents, setAgents] = useState(agentList.map(([name, description]) => ({ name, description, status: "ready" })));
  useEffect(() => { getAgents().then((data) => setAgents(data.agents || [])).catch(() => {}); }, []);
  return <div className="page-wrap"><PageHeading eyebrow="AGENT ARCHITECTURE" title="A team with distinct roles." description="The orchestrator assigns complementary reviews and keeps evidence gaps visible." />
    <section className="panel architecture-panel"><div className="architecture-title"><span className="eyebrow">COORDINATED VERIFICATION FLOW</span><span className="mode-pill"><span className="pulse-dot" /> Orchestrator ready</span></div>
      <div className="architecture-flow"><div className="arch-start"><div className="arch-icon"><MessageSquareText size={20} /></div><b>User input</b><span>Text or URL</span></div><div className="arch-connector"><i /></div><div className="arch-orchestrator"><div className="arch-icon"><Sparkles size={21} /></div><b>Master Orchestrator</b><span>Plans tasks · coordinates agents · preserves uncertainty</span></div><div className="arch-branch">{agents.map((agent, i) => { const Icon = agentList[i % agentList.length][2]; return <div className="arch-agent" key={agent.name}><div className={`agent-icon icon-${i % 6}`}><Icon size={17} /></div><div><b>{agent.name}</b><span>{agent.description}</span></div><span className="agent-ready"><i />{agent.status || "ready"}</span></div>; })}</div><div className="arch-connector"><i /></div><div className="arch-result"><div className="arch-icon"><ShieldCheck size={20} /></div><div><b>Evidence-aware report</b><span>Risk · Confidence · Findings · Next steps</span></div></div></div>
    </section>
    <div className="agent-principles">{[[ShieldCheck, "Independent roles", "Specialists focus on different signals; agreement is not treated as proof."], [BookOpenCheck, "Evidence transparency", "Only sources actually consulted appear as references in a report."], [CircleHelp, "Uncertainty preserved", "Missing evidence stays visible as “needs more evidence.”"]].map(([Icon, title, text]) => <article className="principle-card" key={title}><Icon size={19} /><b>{title}</b><p>{text}</p></article>)}</div>
    
  </div>;
}

function AboutPage() {
  return <div className="page-wrap"><PageHeading eyebrow="ABOUT THE PROJECT" title="Digital trust, without false certainty." description="Verity AI demonstrates a transparent, agent-coordinated approach to content and URL review." />
    <div className="about-hero panel"><div className="about-symbol"><ShieldCheck size={30} /></div><div><span className="eyebrow">A DECISION-SUPPORT TOOL</span><h2>Help people pause, inspect, and make better-informed decisions.</h2><p>Online claims and links can be difficult to evaluate. Verity organizes practical signals into a report that separates observations from independently verified evidence.</p></div></div>
    <div className="about-grid"><section className="panel about-card"><div className="metric-icon metric-blue"><Radar size={18} /></div><h3>What it does</h3><p>Coordinates content, URL, phishing, fact-check, risk, and report agents. Each check stores its inputs and findings privately under the signed-in account.</p></section><section className="panel about-card"><div className="metric-icon metric-violet"><CircleHelp size={18} /></div><h3>What it does not do</h3><p>It cannot guarantee truth or safety. A low-risk result is not proof. In demo mode, analysis is heuristic and there are no live evidence sources unless a provider is configured.</p></section></div>
    <section className="panel about-privacy"><div><LockKeyhole size={18} /><h3>Privacy & safety by design</h3></div><ul><li>Passwords are hashed on the backend, and API routes require a signed token.</li><li>Reports and history are scoped to the current account.</li><li>Submitted URLs are inspected as strings; the backend does not open or crawl them.</li><li>External reputation checks are optional and only run when you configure a provider key.</li></ul></section>
    <div className="about-links"><Link className="button button-primary" to="/agents">Explore the agent workflow <ArrowRight size={16} /></Link><Link className="button button-outline" to="/verify">Run a verification <ArrowRight size={16} /></Link></div>
  </div>;
}
export default App;