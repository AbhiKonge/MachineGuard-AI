
import { useEffect, useState } from "react";
import { getPredictionHistory } from "../services/api";

function PredictionHistory() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchHistory = async () => {
    try {
      setLoading(true);
      setError("");

      const data = await getPredictionHistory();
      setHistory(data.history || []);
    } catch (err) {
      setError(err.message || "Unable to load prediction history.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const getConditionStyle = (condition) => {
    if (condition === "High Concern") {
      return "bg-rose-400/10 text-rose-300";
    }

    if (condition === "Needs Inspection") {
      return "bg-amber-400/10 text-amber-300";
    }

    return "bg-emerald-400/10 text-emerald-300";
  };

  const getRiskStyle = (risk) => {
    if (risk === "High") return "text-rose-300";
    if (risk === "Medium") return "text-amber-300";
    return "text-emerald-300";
  };

  return (
    <div className="mx-auto max-w-[1500px] space-y-7 p-5 md:p-8">

      {/* Page Heading */}
      <section>
        <div className="flex items-center gap-2 text-xs text-slate-500">
          <span>Workspace</span>
          <span>/</span>
          <span className="text-cyan-400">Prediction History</span>
        </div>

        <h1 className="mt-3 text-2xl font-bold md:text-3xl">
          Prediction History
        </h1>

        <p className="mt-2 text-sm text-slate-400">
          View historical machine predictions retrieved from PostgreSQL.
        </p>
      </section>

      {/* Summary */}
      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">

        <div className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-5">
          <p className="text-xs text-slate-400">Total Predictions</p>
          <h2 className="mt-3 text-3xl font-bold text-cyan-300">
            {history.length}
          </h2>
        </div>

        <div className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-5">
          <p className="text-xs text-slate-400">Needs Inspection</p>
          <h2 className="mt-3 text-3xl font-bold text-amber-300">
            {history.filter(
              (item) => item.combined_condition === "Needs Inspection"
            ).length}
          </h2>
        </div>

        <div className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-5">
          <p className="text-xs text-slate-400">High Concern</p>
          <h2 className="mt-3 text-3xl font-bold text-rose-300">
            {history.filter(
              (item) => item.combined_condition === "High Concern"
            ).length}
          </h2>
        </div>

      </section>

      {/* History Table */}
      <section className="overflow-hidden rounded-2xl border border-white/[0.07] bg-[#101a2c]">

        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-white/[0.06] p-5">
          <div>
            <h2 className="font-bold">Saved Predictions</h2>
            <p className="mt-1 text-xs text-slate-500">
              Latest prediction records from the database
            </p>
          </div>

          <button
            onClick={fetchHistory}
            disabled={loading}
            className="rounded-xl border border-cyan-400/20 px-4 py-2 text-xs font-semibold text-cyan-300 transition hover:bg-cyan-400/10 disabled:opacity-50"
          >
            {loading ? "Loading..." : "↻ Refresh"}
          </button>
        </div>

        {loading ? (
          <div className="p-12 text-center text-sm text-slate-400">
            Loading prediction history...
          </div>
        ) : error ? (
          <div className="m-5 rounded-xl border border-rose-400/20 bg-rose-400/10 p-4 text-sm text-rose-300">
            {error}
          </div>
        ) : history.length === 0 ? (
          <div className="p-12 text-center text-sm text-slate-400">
            No prediction records found.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[1100px] text-left text-sm">

              <thead className="bg-white/[0.02] text-[10px] uppercase tracking-wider text-slate-500">
                <tr>
                  <th className="px-5 py-4">Machine</th>
                  <th className="px-5 py-4">Date & Time</th>
                  <th className="px-5 py-4">Failure Probability</th>
                  <th className="px-5 py-4">Risk</th>
                  <th className="px-5 py-4">Anomaly Score</th>
                  <th className="px-5 py-4">Anomaly Status</th>
                  <th className="px-5 py-4">Machine Condition</th>
                </tr>
              </thead>

              <tbody>
                {history.map((item) => (
                  <tr
                    key={item.prediction_id}
                    className="border-t border-white/[0.05] transition hover:bg-white/[0.02]"
                  >
                    <td className="px-5 py-5">
                      <p className="font-semibold text-white">
                        {item.machine_name || "Unnamed Machine"}
                      </p>
                      <p className="mt-1 text-xs text-cyan-300">
                        {item.machine_code}
                      </p>
                    </td>

                    <td className="px-5 py-5 text-xs text-slate-400">
                      {new Date(item.created_at).toLocaleString()}
                    </td>

                    <td className="px-5 py-5 font-semibold text-cyan-300">
                      {Number(item.failure_probability).toFixed(2)}%
                    </td>

                    <td className={`px-5 py-5 font-semibold ${getRiskStyle(item.risk_level)}`}>
                      {item.risk_level}
                    </td>

                    <td className="px-5 py-5 font-semibold text-blue-300">
                      {Number(item.anomaly_score).toFixed(4)}
                    </td>

                    <td className="px-5 py-5">
                      <span className={`rounded-full px-3 py-1.5 text-[10px] font-semibold ${
                        item.anomaly_status === "Anomalous"
                          ? "bg-rose-400/10 text-rose-300"
                          : "bg-emerald-400/10 text-emerald-300"
                      }`}>
                        {item.anomaly_status}
                      </span>
                    </td>

                    <td className="px-5 py-5">
                      <span className={`rounded-full px-3 py-1.5 text-[10px] font-semibold ${getConditionStyle(item.combined_condition)}`}>
                        {item.combined_condition}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>

            </table>
          </div>
        )}

      </section>

    </div>
  );
}

export default PredictionHistory;
