
import { useEffect, useState } from "react";
import { getPredictionHistory } from "../services/api";

const sensorNames = [
  "Air Temperature",
  "Process Temperature",
  "Rotational Speed",
  "Torque",
  "Tool Wear",
];

function Predictions() {
  const [history, setHistory] = useState([]);
  const [selectedMachine, setSelectedMachine] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchHistory = async () => {
    try {
      setLoading(true);
      setError("");

      const data = await getPredictionHistory();
      const records = data.history || [];

      setHistory(records);

      if (
        !records.some(
          (item) => item.machine_code === selectedMachine
        )
      ) {
        setSelectedMachine(records[0]?.machine_code || "");
      }
    } catch (err) {
      setError(err.message || "Unable to load predictions.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  // Keep only the latest prediction for each machine.
  const latestMachines = Array.from(
    new Map(
      history.map((item) => [item.machine_code, item])
    ).values()
  );

  const result = latestMachines.find(
    (item) => item.machine_code === selectedMachine
  );

  const riskStyles = {
    Low: {
      text: "text-emerald-300",
      background: "bg-emerald-400/10",
      border: "border-emerald-400/20",
      bar: "bg-emerald-400",
    },
    Medium: {
      text: "text-amber-300",
      background: "bg-amber-400/10",
      border: "border-amber-400/20",
      bar: "bg-amber-400",
    },
    High: {
      text: "text-rose-300",
      background: "bg-rose-400/10",
      border: "border-rose-400/20",
      bar: "bg-rose-400",
    },
  };

  const style = result
    ? riskStyles[result.risk_level] || riskStyles.Low
    : riskStyles.Low;

  const probability = result
    ? Number(result.failure_probability)
    : 0;

  const sensors = result
    ? [
        `${result.air_temperature} K`,
        `${result.process_temperature} K`,
        `${result.rotational_speed} RPM`,
        `${result.torque} Nm`,
        `${result.tool_wear} min`,
      ]
    : [];

  const recommendation = result
    ? result.risk_level === "High"
      ? "Prioritize machine inspection and verify sensor readings."
      : result.risk_level === "Medium"
        ? "Review machine operating conditions and consider a maintenance inspection."
        : "Continue routine monitoring. The failure classifier indicates a low risk level."
    : "";

  return (
    <div className="mx-auto max-w-[1500px] space-y-7 p-5 md:p-8">

      {/* Header */}
      <section>
        <div className="flex items-center gap-2 text-xs text-slate-500">
          Workspace / <span className="text-cyan-400">Predictions</span>
        </div>

        <h1 className="mt-3 text-2xl font-bold md:text-3xl">
          Failure Predictions
        </h1>

        <p className="mt-2 text-sm text-slate-400">
          Analyze actual machine failure probabilities using your trained Random Forest model.
        </p>
      </section>

      {/* Live Data Notice */}
      <div className="rounded-xl border border-emerald-400/20 bg-emerald-400/[0.05] p-4">
        <p className="text-sm font-semibold text-emerald-300">
          ✓ Live Prediction Data Connected
        </p>
        <p className="mt-1 text-xs leading-5 text-slate-400">
          Actual predictions retrieved from PostgreSQL through the Express API.
          Each machine displays its latest saved prediction.
        </p>
      </div>

      {loading ? (
        <div className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-12 text-center text-sm text-slate-400">
          Loading machine predictions...
        </div>
      ) : error ? (
        <div className="rounded-xl border border-rose-400/20 bg-rose-400/10 p-5 text-sm text-rose-300">
          {error}
          <button
            onClick={fetchHistory}
            className="ml-3 underline"
          >
            Try again
          </button>
        </div>
      ) : latestMachines.length === 0 ? (
        <div className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-12 text-center">
          <p className="font-semibold text-white">
            No prediction records found
          </p>
          <p className="mt-2 text-sm text-slate-400">
            Generate a prediction from Machine Monitoring first.
          </p>
        </div>
      ) : (
        <>
          {/* Machine Selection */}
          <section className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-6">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <label className="block text-sm font-semibold">
                Select Machine
              </label>

              <button
                onClick={fetchHistory}
                disabled={loading}
                className="rounded-lg border border-cyan-400/20 px-3 py-2 text-xs text-cyan-300 hover:bg-cyan-400/10 disabled:opacity-50"
              >
                ↻ Refresh
              </button>
            </div>

            <select
              value={selectedMachine}
              onChange={(e) => setSelectedMachine(e.target.value)}
              className="mt-3 w-full max-w-md rounded-xl border border-white/10 bg-[#0b1425] px-4 py-3 text-sm text-white outline-none focus:border-cyan-400"
            >
              {latestMachines.map((machine) => (
                <option
                  key={machine.machine_code}
                  value={machine.machine_code}
                >
                  {machine.machine_code} - {machine.machine_name}
                </option>
              ))}
            </select>

            <p className="mt-3 text-xs text-slate-500">
              Showing latest saved prediction for {result?.machine_name}.
            </p>
          </section>

          {/* Main Prediction */}
          {result && (
            <>
              <section className="grid gap-6 xl:grid-cols-3">

                {/* Probability Card */}
                <div className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-6 xl:col-span-2">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div>
                      <h2 className="font-bold">Failure Probability</h2>
                      <p className="mt-1 text-xs text-slate-500">
                        Random Forest Classification · Level 1
                      </p>
                    </div>

                    <span className="rounded-lg bg-cyan-400/10 px-3 py-2 text-xs font-semibold text-cyan-300">
                      RF MODEL
                    </span>
                  </div>

                  <div className="mt-10 flex flex-wrap items-end gap-3">
                    <h3 className="text-6xl font-bold tracking-tight text-white">
                      {probability.toFixed(2)}%
                    </h3>
                    <span className="mb-2 text-sm text-slate-500">
                      Estimated failure probability
                    </span>
                  </div>

                  <div className="mt-7">
                    <div className="mb-3 flex justify-between text-xs text-slate-500">
                      <span>0% Probability</span>
                      <span>100% Probability</span>
                    </div>

                    <div className="h-3 overflow-hidden rounded-full bg-slate-800">
                      <div
                        className={`h-full rounded-full transition-all duration-500 ${style.bar}`}
                        style={{
                          width: `${Math.min(100, Math.max(0, probability))}%`,
                        }}
                      />
                    </div>
                  </div>

                  <div className="mt-7 grid grid-cols-3 gap-3 text-center">
                    <div className="rounded-xl bg-emerald-400/5 p-3">
                      <p className="text-xs text-slate-500">Low</p>
                      <p className="mt-1 text-xs font-semibold text-emerald-300">
                        Below 30%
                      </p>
                    </div>
                    <div className="rounded-xl bg-amber-400/5 p-3">
                      <p className="text-xs text-slate-500">Medium</p>
                      <p className="mt-1 text-xs font-semibold text-amber-300">
                        30–59%
                      </p>
                    </div>
                    <div className="rounded-xl bg-rose-400/5 p-3">
                      <p className="text-xs text-slate-500">High</p>
                      <p className="mt-1 text-xs font-semibold text-rose-300">
                        60% and above
                      </p>
                    </div>
                  </div>
                </div>

                {/* Risk Card */}
                <div className={`rounded-2xl border ${style.border} ${style.background} p-6`}>
                  <p className="text-sm font-semibold text-slate-300">
                    Predicted Risk Level
                  </p>

                  <div className="mt-8 flex h-36 items-center justify-center">
                    <div className={`flex h-32 w-32 items-center justify-center rounded-full border-4 ${style.border}`}>
                      <div className="text-center">
                        <p className={`text-2xl font-bold ${style.text}`}>
                          {result.risk_level}
                        </p>
                        <p className="mt-1 text-[10px] text-slate-500">
                          RISK LEVEL
                        </p>
                      </div>
                    </div>
                  </div>

                  <div className="mt-7 border-t border-white/10 pt-5">
                    <p className="text-xs text-slate-400">Machine Code</p>
                    <p className="mt-2 font-bold">{result.machine_code}</p>
                    <p className="mt-4 text-xs text-slate-400">Machine Name</p>
                    <p className="mt-2 text-sm font-semibold">
                      {result.machine_name}
                    </p>
                    <p className="mt-4 text-xs text-slate-400">Machine Type</p>
                    <p className="mt-2 text-sm font-semibold">
                      Type {result.machine_type}
                    </p>
                  </div>
                </div>
              </section>

              {/* Recommendation */}
              <section className="rounded-2xl border border-cyan-400/15 bg-gradient-to-r from-cyan-500/[0.08] to-blue-500/[0.04] p-6">
                <div className="flex items-start gap-4">
                  <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-cyan-400/10 text-xl text-cyan-300">
                    ✦
                  </div>
                  <div>
                    <h3 className="font-bold text-cyan-300">
                      Maintenance Recommendation
                    </h3>
                    <p className="mt-2 text-sm leading-6 text-slate-300">
                      {recommendation}
                    </p>
                  </div>
                </div>
              </section>

              {/* Sensor Details */}
              <section className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-6">
                <h3 className="font-bold">Input Sensor Parameters</h3>
                <p className="mt-1 text-xs text-slate-500">
                  Actual sensor values from the selected machine's latest prediction
                </p>

                <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
                  {sensorNames.map((name, index) => (
                    <div key={name} className="rounded-xl border border-white/5 bg-[#0b1425] p-4">
                      <p className="text-xs text-slate-500">{name}</p>
                      <p className="mt-3 text-lg font-bold text-cyan-300">
                        {sensors[index]}
                      </p>
                    </div>
                  ))}
                </div>
              </section>

              {/* Model Details */}
              <section className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-6">
                <h3 className="font-bold">Model Information</h3>

                <div className="mt-5 grid gap-5 sm:grid-cols-3">
                  <div>
                    <p className="text-xs text-slate-500">Algorithm</p>
                    <p className="mt-2 text-sm font-semibold">Random Forest</p>
                  </div>
                  <div>
                    <p className="text-xs text-slate-500">Prediction Type</p>
                    <p className="mt-2 text-sm font-semibold">Binary Classification</p>
                  </div>
                  <div>
                    <p className="text-xs text-slate-500">Model Accuracy (Test)</p>
                    <p className="mt-2 text-sm font-semibold text-cyan-300">97.5%</p>
                  </div>
                </div>

                <p className="mt-5 text-[11px] leading-5 text-slate-500">
                  The 97.5% figure is the previously measured test accuracy.
                  It is not the confidence of an individual prediction.
                  Displayed prediction values come from your saved model outputs.
                </p>
              </section>
            </>
          )}
        </>
      )}

    </div>
  );
}

export default Predictions;
