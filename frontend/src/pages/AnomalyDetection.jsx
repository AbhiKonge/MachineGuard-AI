
import { useEffect, useState } from "react";
import { getPredictionHistory } from "../services/api";

const sensorNames = [
  "Air Temperature",
  "Process Temperature",
  "Rotational Speed",
  "Torque",
  "Tool Wear",
];

const threshold = 1.123767;

function AnomalyDetection() {
  const [history, setHistory] = useState([]);
  const [selectedMachine, setSelectedMachine] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchHistory = async () => {
    try {
      setLoading(true);
      setError("");

      const data = await getPredictionHistory();

      // Sort newest first and keep the latest prediction per machine.
      const records = [...(data.history || [])].sort(
        (a, b) =>
          new Date(b.created_at).getTime() -
          new Date(a.created_at).getTime()
      );

      setHistory(records);

      const latestMachines = Array.from(
        new Map(
          records.map((item) => [item.machine_code, item])
        ).values()
      );

      if (
        !latestMachines.some(
          (item) => item.machine_code === selectedMachine
        )
      ) {
        setSelectedMachine(latestMachines[0]?.machine_code || "");
      }
    } catch (err) {
      setError(err.message || "Unable to load anomaly results.");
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

  const isAnomalous = result?.anomaly_status === "Anomalous";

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
    ? isAnomalous
      ? "The saved LOF result indicates an unusual sensor pattern. Review the machine's operating conditions and consider a physical inspection."
      : "No unusual sensor pattern was identified by the LOF model in this reading. Continue routine monitoring."
    : "";

  const score = result ? Number(result.anomaly_score) : 0;

  return (
    <div className="mx-auto max-w-[1500px] space-y-7 p-5 md:p-8">

      {/* Header */}
      <section>
        <div className="flex items-center gap-2 text-xs text-slate-500">
          Workspace / <span className="text-cyan-400">Anomaly Detection</span>
        </div>

        <h1 className="mt-3 text-2xl font-bold md:text-3xl">
          Anomaly Detection
        </h1>

        <p className="mt-2 text-sm text-slate-400">
          Identify unusual machine operating patterns using your trained Local Outlier Factor model.
        </p>
      </section>

      {/* Live Data Notice */}
      <section className="rounded-xl border border-emerald-400/20 bg-emerald-400/[0.05] p-4">
        <p className="text-sm font-semibold text-emerald-300">
          ✓ Live Anomaly Detection Data Connected
        </p>
        <p className="mt-1 text-xs leading-5 text-slate-400">
          Actual LOF anomaly scores and statuses retrieved from PostgreSQL.
          Each machine displays its latest saved prediction.
        </p>
      </section>

      {loading ? (
        <div className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-12 text-center text-sm text-slate-400">
          Loading anomaly detection results...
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
            No anomaly records found
          </p>
          <p className="mt-2 text-sm text-slate-400">
            Generate a machine prediction from Machine Monitoring first.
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
              Selected machine: {result?.machine_name}
            </p>
          </section>

          {/* Main Results */}
          {result && (
            <>
              <section className="grid gap-6 xl:grid-cols-3">

                {/* Score Card */}
                <div className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-6 xl:col-span-2">

                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div>
                      <h2 className="font-bold">Anomaly Score Analysis</h2>
                      <p className="mt-1 text-xs text-slate-500">
                        Local Outlier Factor · Level 2
                      </p>
                    </div>

                    <span className="rounded-lg bg-blue-400/10 px-3 py-2 text-xs font-semibold text-blue-300">
                      LOF MODEL
                    </span>
                  </div>

                  <div className="mt-9">
                    <p className="text-xs text-slate-500">
                      Calculated anomaly score
                    </p>

                    <h3 className="mt-3 text-5xl font-bold tracking-tight text-white">
                      {score.toFixed(4)}
                    </h3>

                    <p className="mt-3 text-xs text-slate-500">
                      Configured detection threshold: {threshold.toFixed(6)}
                    </p>
                  </div>

                  <div className="mt-8">
                    <div className="mb-3 flex justify-between text-xs text-slate-500">
                      <span>Normal region</span>
                      <span>Anomaly threshold</span>
                    </div>

                    <div className="relative h-3 overflow-hidden rounded-full bg-slate-800">
                      <div className="absolute left-0 top-0 h-full w-full bg-gradient-to-r from-emerald-400/70 via-amber-400/60 to-rose-400/70" />

                      <div
                        className="absolute top-0 h-full w-1 bg-white shadow-lg"
                        style={{
                          left: `${Math.min((score / 1.6) * 100, 100)}%`,
                        }}
                      />
                    </div>
                  </div>

                  <div className="mt-6 grid gap-3 sm:grid-cols-2">
                    <div className="rounded-xl bg-[#0b1425] p-4">
                      <p className="text-xs text-slate-500">
                        Anomaly Threshold
                      </p>
                      <p className="mt-2 text-xl font-bold text-cyan-300">
                        {threshold.toFixed(4)}
                      </p>
                    </div>

                    <div className="rounded-xl bg-[#0b1425] p-4">
                      <p className="text-xs text-slate-500">
                        Score Comparison
                      </p>
                      <p className={`mt-2 text-xl font-bold ${
                        isAnomalous
                          ? "text-rose-300"
                          : "text-emerald-300"
                      }`}>
                        {isAnomalous ? "Above threshold" : "Below threshold"}
                      </p>
                    </div>
                  </div>
                </div>

                {/* Status Card */}
                <div className={`rounded-2xl border p-6 ${
                  isAnomalous
                    ? "border-rose-400/20 bg-rose-400/[0.05]"
                    : "border-emerald-400/20 bg-emerald-400/[0.05]"
                }`}>

                  <p className="text-sm font-semibold text-slate-300">
                    Detection Result
                  </p>

                  <div className="mt-8 flex justify-center">
                    <div className={`flex h-36 w-36 items-center justify-center rounded-full border-4 ${
                      isAnomalous
                        ? "border-rose-400/30 bg-rose-400/10"
                        : "border-emerald-400/30 bg-emerald-400/10"
                    }`}>
                      <div className="text-center">
                        <p className={`text-2xl font-bold ${
                          isAnomalous ? "text-rose-300" : "text-emerald-300"
                        }`}>
                          {isAnomalous ? "!" : "✓"}
                        </p>
                        <p className={`mt-1 text-sm font-bold ${
                          isAnomalous ? "text-rose-300" : "text-emerald-300"
                        }`}>
                          {result.anomaly_status}
                        </p>
                      </div>
                    </div>
                  </div>

                  <div className="mt-8 border-t border-white/10 pt-5">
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
                    ◈
                  </div>

                  <div>
                    <h3 className="font-bold text-cyan-300">
                      Inspection Recommendation
                    </h3>

                    <p className="mt-2 text-sm leading-6 text-slate-300">
                      {recommendation}
                    </p>
                  </div>
                </div>
              </section>

              {/* Sensor Details */}
              <section className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-6">
                <h3 className="font-bold">Sensor Parameter Analysis</h3>

                <p className="mt-1 text-xs text-slate-500">
                  Five sensor inputs associated with the selected prediction
                </p>

                <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
                  {sensorNames.map((name, index) => (
                    <div
                      key={name}
                      className="rounded-xl border border-white/5 bg-[#0b1425] p-4"
                    >
                      <p className="text-xs text-slate-500">{name}</p>
                      <p className="mt-3 text-lg font-bold text-cyan-300">
                        {sensors[index]}
                      </p>
                    </div>
                  ))}
                </div>
              </section>

              {/* Model Information */}
              <section className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-6">
                <h3 className="font-bold">LOF Model Information</h3>

                <div className="mt-5 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
                  <div>
                    <p className="text-xs text-slate-500">Algorithm</p>
                    <p className="mt-2 text-sm font-semibold">
                      Local Outlier Factor
                    </p>
                  </div>

                  <div>
                    <p className="text-xs text-slate-500">Neighbors</p>
                    <p className="mt-2 text-sm font-semibold">25</p>
                  </div>

                  <div>
                    <p className="text-xs text-slate-500">Distance Metric</p>
                    <p className="mt-2 text-sm font-semibold">
                      Minkowski (p = 1.5)
                    </p>
                  </div>

                  <div>
                    <p className="text-xs text-slate-500">Validation FPR</p>
                    <p className="mt-2 text-sm font-semibold text-cyan-300">
                      8.01%
                    </p>
                  </div>
                </div>

                <p className="mt-5 text-[11px] leading-5 text-slate-500">
                  The threshold and validation false-positive rate refer to
                  your selected LOF experiment. An anomaly indicates an
                  unusual pattern, not a guaranteed machine failure.
                </p>
              </section>
            </>
          )}
        </>
      )}

    </div>
  );
}

export default AnomalyDetection;
