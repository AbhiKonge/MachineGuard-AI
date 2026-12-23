
import { useState } from "react"

const demoResults = {
  "M-001": {
    name: "CNC Milling Machine",
    probability: 12.5,
    risk: "Low",
    anomalyScore: 0.9850,
    anomalyStatus: "Normal",
    condition: "No Strong Warning",
    recommendation: "Both models indicate no strong warning in this demonstration. Continue routine machine monitoring.",
    sensors: ["298.5 K", "308.2 K", "1500 RPM", "42.5 Nm", "120 min"],
  },
  "M-002": {
    name: "Hydraulic Press",
    probability: 44.0,
    risk: "Medium",
    anomalyScore: 1.1850,
    anomalyStatus: "Anomalous",
    condition: "Needs Inspection",
    recommendation: "LOF detected an unusual sensor pattern. Review machine operating conditions and arrange an inspection.",
    sensors: ["300.1 K", "310.5 K", "1450 RPM", "55.2 Nm", "180 min"],
  },
  "M-003": {
    name: "Industrial Lathe",
    probability: 78.0,
    risk: "High",
    anomalyScore: 1.2450,
    anomalyStatus: "Anomalous",
    condition: "High Concern",
    recommendation: "Both models indicate elevated concern. Prioritize machine inspection and verify the sensor measurements.",
    sensors: ["302.5 K", "312.8 K", "1300 RPM", "68.5 Nm", "220 min"],
  },
}

const sensorNames = [
  "Air Temperature",
  "Process Temperature",
  "Rotational Speed",
  "Torque",
  "Tool Wear",
]

function CombinedResults() {
  const [selectedMachine, setSelectedMachine] = useState("M-001")

  const result = demoResults[selectedMachine]

  const conditionStyles = {
    "No Strong Warning": {
      text: "text-emerald-300",
      bg: "bg-emerald-400/10",
      border: "border-emerald-400/20",
      icon: "✓",
    },
    "Needs Inspection": {
      text: "text-amber-300",
      bg: "bg-amber-400/10",
      border: "border-amber-400/20",
      icon: "!",
    },
    "High Concern": {
      text: "text-rose-300",
      bg: "bg-rose-400/10",
      border: "border-rose-400/20",
      icon: "⚠",
    },
  }

  const conditionStyle = conditionStyles[result.condition]

  return (
    <div className="mx-auto max-w-[1500px] space-y-7 p-5 md:p-8">

      {/* HEADER */}
      <section>
        <div className="flex items-center gap-2 text-xs text-slate-500">
          Workspace / <span className="text-cyan-400">Combined AI Results</span>
        </div>

        <h1 className="mt-3 text-2xl font-bold md:text-3xl">
          Combined AI Analysis
        </h1>

        <p className="mt-2 text-sm text-slate-400">
          Unified machine health assessment using two machine learning models.
        </p>
      </section>

      {/* DEMO NOTICE */}
      <section className="rounded-xl border border-amber-400/20 bg-amber-400/[0.05] p-4">
        <p className="text-sm font-semibold text-amber-300">
          Demonstration results
        </p>
        <p className="mt-1 text-xs leading-5 text-slate-400">
          The results on this page are illustrative examples of the combined
          decision logic. Actual model predictions will be connected later.
        </p>
      </section>

      {/* MACHINE SELECTOR */}
      <section className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-6">
        <label className="mb-3 block text-sm font-semibold">
          Select Machine
        </label>

        <select
          value={selectedMachine}
          onChange={(e) => setSelectedMachine(e.target.value)}
          className="w-full max-w-md rounded-xl border border-white/10 bg-[#0b1425] px-4 py-3 text-sm text-white outline-none focus:border-cyan-400"
        >
          {Object.keys(demoResults).map((id) => (
            <option key={id} value={id}>
              {id} - {demoResults[id].name}
            </option>
          ))}
        </select>

        <p className="mt-3 text-xs text-slate-500">
          Selected machine: {result.name} ({selectedMachine})
        </p>
      </section>

      {/* FINAL CONDITION */}
      <section className={`rounded-2xl border ${conditionStyle.border} ${conditionStyle.bg} p-7`}>
        <div className="flex flex-wrap items-center justify-between gap-5">
          <div>
            <p className="text-xs font-semibold tracking-widest text-slate-400">
              COMBINED MACHINE CONDITION
            </p>

            <h2 className={`mt-3 text-3xl font-bold ${conditionStyle.text}`}>
              {result.condition}
            </h2>

            <p className="mt-3 max-w-xl text-sm leading-6 text-slate-400">
              {result.recommendation}
            </p>
          </div>

          <div className={`flex h-24 w-24 items-center justify-center rounded-2xl border ${conditionStyle.border} text-5xl ${conditionStyle.text}`}>
            {conditionStyle.icon}
          </div>
        </div>
      </section>

      {/* MODEL OUTPUTS */}
      <section>
        <div className="mb-4">
          <h3 className="font-bold">Two-Level AI Analysis</h3>
          <p className="mt-1 text-xs text-slate-500">
            Individual model outputs for the selected machine
          </p>
        </div>

        <div className="grid gap-6 xl:grid-cols-2">

          {/* RANDOM FOREST */}
          <div className="rounded-2xl border border-cyan-400/15 bg-[#101a2c] p-6">
            <div className="flex items-center justify-between">
              <div>
                <span className="text-[10px] font-bold tracking-widest text-cyan-300">
                  LEVEL 01
                </span>
                <h3 className="mt-2 text-lg font-bold">
                  Failure Prediction
                </h3>
                <p className="mt-1 text-xs text-slate-500">
                  Random Forest Classifier
                </p>
              </div>

              <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-cyan-400/10 text-xl text-cyan-300">
                ◈
              </div>
            </div>

            <div className="mt-8">
              <p className="text-xs text-slate-500">Failure Probability</p>

              <p className="mt-2 text-4xl font-bold text-white">
                {result.probability.toFixed(2)}%
              </p>

              <div className="mt-5 h-2 overflow-hidden rounded-full bg-slate-800">
                <div
                  className="h-full rounded-full bg-gradient-to-r from-cyan-400 to-blue-500"
                  style={{ width: `${result.probability}%` }}
                />
              </div>
            </div>

            <div className="mt-7 flex items-center justify-between border-t border-white/[0.06] pt-5">
              <span className="text-xs text-slate-400">Risk Classification</span>
              <span className={`rounded-lg px-3 py-2 text-xs font-bold ${
                result.risk === "High"
                  ? "bg-rose-400/10 text-rose-300"
                  : result.risk === "Medium"
                    ? "bg-amber-400/10 text-amber-300"
                    : "bg-emerald-400/10 text-emerald-300"
              }`}>
                {result.risk} Risk
              </span>
            </div>
          </div>

          {/* LOF */}
          <div className="rounded-2xl border border-blue-400/15 bg-[#101a2c] p-6">
            <div className="flex items-center justify-between">
              <div>
                <span className="text-[10px] font-bold tracking-widest text-blue-300">
                  LEVEL 02
                </span>
                <h3 className="mt-2 text-lg font-bold">
                  Anomaly Detection
                </h3>
                <p className="mt-1 text-xs text-slate-500">
                  Local Outlier Factor
                </p>
              </div>

              <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-400/10 text-xl text-blue-300">
                ◎
              </div>
            </div>

            <div className="mt-8">
              <p className="text-xs text-slate-500">Anomaly Score</p>

              <p className="mt-2 text-4xl font-bold text-white">
                {result.anomalyScore.toFixed(4)}
              </p>

              <p className="mt-3 text-xs text-slate-500">
                Detection threshold: 1.123767
              </p>
            </div>

            <div className="mt-7 flex items-center justify-between border-t border-white/[0.06] pt-5">
              <span className="text-xs text-slate-400">Pattern Classification</span>
              <span className={`rounded-lg px-3 py-2 text-xs font-bold ${
                result.anomalyStatus === "Anomalous"
                  ? "bg-rose-400/10 text-rose-300"
                  : "bg-emerald-400/10 text-emerald-300"
              }`}>
                {result.anomalyStatus}
              </span>
            </div>
          </div>
        </div>
      </section>

      {/* DECISION LOGIC */}
      <section className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-6">
        <h3 className="font-bold">Combined Decision Logic</h3>
        <p className="mt-1 text-xs text-slate-500">
          How the two model outputs contribute to the final condition
        </p>

        <div className="mt-6 grid gap-4 md:grid-cols-3">
          <div className="rounded-xl border border-emerald-400/10 bg-emerald-400/[0.04] p-4">
            <p className="text-xs font-bold text-emerald-300">NO STRONG WARNING</p>
            <p className="mt-3 text-xs leading-5 text-slate-400">
              RF is not High risk and LOF identifies a Normal pattern.
            </p>
          </div>

          <div className="rounded-xl border border-amber-400/10 bg-amber-400/[0.04] p-4">
            <p className="text-xs font-bold text-amber-300">NEEDS INSPECTION</p>
            <p className="mt-3 text-xs leading-5 text-slate-400">
              Either RF identifies High risk or LOF identifies an Anomalous pattern,
              but not both together.
            </p>
          </div>

          <div className="rounded-xl border border-rose-400/10 bg-rose-400/[0.04] p-4">
            <p className="text-xs font-bold text-rose-300">HIGH CONCERN</p>
            <p className="mt-3 text-xs leading-5 text-slate-400">
              RF identifies High risk and LOF identifies an Anomalous pattern.
            </p>
          </div>
        </div>
      </section>

      {/* SENSOR VALUES */}
      <section className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-6">
        <h3 className="font-bold">Machine Sensor Information</h3>
        <p className="mt-1 text-xs text-slate-500">
          Sensor inputs associated with this demonstration result
        </p>

        <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
          {sensorNames.map((name, index) => (
            <div key={name} className="rounded-xl border border-white/5 bg-[#0b1425] p-4">
              <p className="text-xs text-slate-500">{name}</p>
              <p className="mt-3 text-lg font-bold text-cyan-300">
                {result.sensors[index]}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* FOOTER NOTE */}
      <p className="text-center text-[11px] leading-5 text-slate-600">
        Combined decision rules are initial project logic, not validated
        real-world maintenance decisions. Actual model outputs will be
        integrated through the Python prediction service.
      </p>

    </div>
  )
}

export default CombinedResults
