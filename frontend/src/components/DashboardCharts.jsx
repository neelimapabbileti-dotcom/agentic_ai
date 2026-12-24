import { Link } from "react-router-dom";
import {
  Area, AreaChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { ArrowRight, BarChart3, Shield } from "lucide-react";

export default function DashboardCharts({ chartData, riskData, total }) {
  return (
    <div className="dashboard-columns">
      <section className="panel chart-panel">
        <div className="panel-heading">
          <div><h3>Verification activity</h3><p>Your recent analysis volume</p></div>
          <span className="chart-period">Last 7 days</span>
        </div>
        {chartData.length ? (
          <ResponsiveContainer width="100%" height={220}>
            <AreaChart data={chartData}>
              <defs>
                <linearGradient id="activityFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#52a7ff" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#52a7ff" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid stroke="#202c40" vertical={false} />
              <XAxis dataKey="day" tickLine={false} axisLine={false} tick={{ fill: "#8290a7", fontSize: 11 }} />
              <YAxis allowDecimals={false} tickLine={false} axisLine={false} tick={{ fill: "#8290a7", fontSize: 11 }} />
              <Tooltip contentStyle={{ background: "#111c2c", border: "1px solid #25334a", borderRadius: 12, color: "#f2f6ff" }} />
              <Area type="monotone" dataKey="count" stroke="#52a7ff" strokeWidth={2} fill="url(#activityFill)" />
            </AreaChart>
          </ResponsiveContainer>
        ) : (
          <div className="empty-chart">
            <BarChart3 size={28} />
            <span>Your activity appears here after your first check.</span>
            <Link to="/verify">Run a verification <ArrowRight size={14} /></Link>
          </div>
        )}
      </section>
      <section className="panel distribution-panel">
        <div className="panel-heading">
          <div><h3>Risk distribution</h3><p>Results across your checks</p></div>
        </div>
        {riskData.length ? (
          <div className="donut-wrap">
            <ResponsiveContainer width="100%" height={180}>
              <PieChart>
                <Pie data={riskData} dataKey="value" nameKey="name" innerRadius={55} outerRadius={76} paddingAngle={4} stroke="none">
                  {riskData.map((item) => <Cell key={item.name} fill={item.color} />)}
                </Pie>
                <Tooltip contentStyle={{ background: "#111c2c", border: "1px solid #25334a", borderRadius: 12, color: "#f2f6ff" }} />
              </PieChart>
            </ResponsiveContainer>
            <div className="donut-center"><b>{total}</b><span>total</span></div>
          </div>
        ) : (
          <div className="empty-donut"><div><Shield size={22} /></div><span>Results will populate as you verify.</span></div>
        )}
        <div className="legend">
          {(riskData.length ? riskData : [{ name: "No results yet", color: "#536178", value: 0 }]).map((item) => (
            <span key={item.name}><i style={{ background: item.color }} />{item.name}<b>{item.value}</b></span>
          ))}
        </div>
      </section>
    </div>
  );
}
