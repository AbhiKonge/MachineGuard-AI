
import { useState, useEffect } from "react";
import {registerMachine, getAllMachines, generatePrediction,} from "../services/api";

const initialValues = {
  machineCode: "",
  machineName: "",
  machineType: "M",
  airTemperature: "",
  processTemperature: "",
  rotationalSpeed: "",
  torque: "",
  toolWear: "",
};

const fields = [
  { name: "airTemperature", label: "Air Temperature", unit: "Kelvin (K)", placeholder: "e.g. 298.5" },
  { name: "processTemperature", label: "Process Temperature", unit: "Kelvin (K)", placeholder: "e.g. 308.2" },
  { name: "rotationalSpeed", label: "Rotational Speed", unit: "RPM", placeholder: "e.g. 1500" },
  { name: "torque", label: "Torque", unit: "Newton Meter (Nm)", placeholder: "e.g. 42.5" },
  { name: "toolWear", label: "Tool Wear", unit: "Minutes", placeholder: "e.g. 120" },
];

function MachineMonitoring() {
  const [values, setValues] = useState(initialValues);
  const [submitted, setSubmitted] = useState(false);
  const [machines, setMachines] = useState([]);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [predictionResult, setPredictionResult] = useState(null);

  // Load registered machines
  const fetchMachines = async () => {
    try {
      const data = await getAllMachines();
      setMachines(data.machines || []);
    } catch (err) {
      setError("Unable to load registered machines.");
    }
  };

  useEffect(() => {
    fetchMachines();
  }, []);

  const handleChange = (event) => {
    const { name, value } = event.target;

    setValues((previous) => ({
      ...previous,
      [name]: value,
    }));

    setSubmitted(false);
    setMessage("");
    setError("");
    setPredictionResult(null);
  };

  // Register machine in PostgreSQL

const handleSubmit = async (event) => {
  event.preventDefault();

  setLoading(true);
  setMessage("");
  setError("");
  setSubmitted(false);
  setPredictionResult(null);

  try {
    // Step 1: Find existing machine
    const machineData = await getAllMachines();

    let machine = (machineData.machines || []).find(
      (item) =>
        item.machine_code.toLowerCase() ===
        values.machineCode.trim().toLowerCase()
    );

    // Step 2: Register only if machine does not exist
    if (machine) {
      if (machine.machine_type !== values.machineType) {
        throw new Error(
          "This machine code already exists with a different machine type."
        );
      }
    } else {
      const registration = await registerMachine({
        machine_code: values.machineCode.trim(),
        machine_name: values.machineName.trim(),
        machine_type: values.machineType,
      });

      machine = registration.machine;
    }

    // Step 3: Generate real ML prediction
    const result = await generatePrediction({
      machine_id: machine.machine_id,
      air_temperature: Number(values.airTemperature),
      process_temperature: Number(values.processTemperature),
      rotational_speed: Number(values.rotationalSpeed),
      torque: Number(values.torque),
      tool_wear: Number(values.toolWear),
    });

    // Step 4: Store actual prediction in React state
    setPredictionResult(result.result);

    setMessage(
      `Prediction generated successfully! Reading ID: ${result.reading.reading_id}`
    );

    setSubmitted(true);

    // Step 5: Refresh machine list
    await fetchMachines();

  } catch (err) {
    setError(
      err.message || "Unable to generate machine prediction."
    );
  } finally {
    setLoading(false);
  }
};



  const resetForm = () => {
    setValues(initialValues);
    setSubmitted(false);
    setMessage("");
    setError("");
    setPredictionResult(null);
  };

  return (
    <div className="mx-auto max-w-[1500px] space-y-7 p-5 md:p-8">

      {/* Page Heading */}
      <section>
        <div className="flex items-center gap-2 text-xs text-slate-500">
          <span>Workspace</span>
          <span>/</span>
          <span className="text-cyan-400">Machine Monitoring</span>
        </div>

        <h1 className="mt-3 text-2xl font-bold md:text-3xl">
          Machine Monitoring
        </h1>

        <p className="mt-2 text-sm text-slate-400">
          Register machines and enter their operating parameters.
        </p>
      </section>

      {/* Information Banner */}
      <section className="rounded-2xl border border-cyan-400/15 bg-gradient-to-r from-cyan-500/10 to-blue-500/5 p-5">
        <div className="flex items-start gap-4">
          <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-cyan-400/10 text-xl text-cyan-300">
            ⚙
          </div>

          <div>
            <h3 className="font-semibold text-cyan-300">
              Machine Sensor Configuration
            </h3>

            <p className="mt-1 text-xs leading-6 text-slate-400">
              Register a machine and provide its five sensor readings
              for the predictive maintenance system.
            </p>
          </div>
        </div>
      </section>

      <div className="grid items-start gap-6 xl:grid-cols-3">

        {/* Input Form */}
        <section className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-6 xl:col-span-2">

          <div className="mb-6 flex items-center justify-between border-b border-white/[0.06] pb-5">
            <div>
              <h2 className="font-bold">Machine Registration</h2>
              <p className="mt-1 text-xs text-slate-500">
                Enter machine details and sensor measurements
              </p>
            </div>

            <span className="rounded-lg bg-cyan-400/10 px-3 py-2 text-[10px] font-semibold text-cyan-300">
              5 PARAMETERS
            </span>
          </div>

          <form onSubmit={handleSubmit} className="space-y-6">

            {/* Machine Details */}
            <div className="grid gap-5 md:grid-cols-2">

              <div>
                <label className="mb-2 block text-sm font-medium text-slate-300">
                  Machine Code
                </label>

                <input
                  type="text"
                  name="machineCode"
                  value={values.machineCode}
                  onChange={handleChange}
                  placeholder="e.g. MG-002"
                  required
                  className="w-full rounded-xl border border-white/10 bg-[#0b1425] px-4 py-3 text-sm text-white outline-none focus:border-cyan-400"
                />
              </div>

              <div>
                <label className="mb-2 block text-sm font-medium text-slate-300">
                  Machine Name
                </label>

                <input
                  type="text"
                  name="machineName"
                  value={values.machineName}
                  onChange={handleChange}
                  placeholder="e.g. Industrial Motor 02"
                  className="w-full rounded-xl border border-white/10 bg-[#0b1425] px-4 py-3 text-sm text-white outline-none focus:border-cyan-400"
                />
              </div>

            </div>

            {/* Machine Type */}
            <div>
              <label className="mb-2 block text-sm font-medium text-slate-300">
                Machine Type
              </label>

              <select
                name="machineType"
                value={values.machineType}
                onChange={handleChange}
                className="w-full rounded-xl border border-white/10 bg-[#0b1425] px-4 py-3 text-sm text-white outline-none focus:border-cyan-400"
              >
                <option value="L">Type L - Low</option>
                <option value="M">Type M - Medium</option>
                <option value="H">Type H - High</option>
              </select>

              <p className="mt-2 text-xs text-slate-600">
                Select the product quality variant.
              </p>
            </div>

            {/* Sensor Inputs */}
            <div className="border-t border-white/[0.06] pt-6">
              <h3 className="mb-5 text-sm font-semibold text-cyan-300">
                Sensor Input Parameters
              </h3>

              <div className="grid gap-5 md:grid-cols-2">
                {fields.map((field, index) => (
                  <div key={field.name}>
                    <label className="mb-2 flex items-center gap-2 text-sm font-medium text-slate-300">
                      <span className="text-cyan-400">0{index + 1}</span>
                      {field.label}
                    </label>

                    <div className="relative">
                      <input
                        type="number"
                        name={field.name}
                        value={values[field.name]}
                        onChange={handleChange}
                        placeholder={field.placeholder}
                        step="any"
                        min="0"
                        required
                        className="w-full rounded-xl border border-white/10 bg-[#0b1425] px-4 py-3 pr-20 text-sm text-white outline-none placeholder:text-slate-600 focus:border-cyan-400 focus:ring-1 focus:ring-cyan-400/20"
                      />

                      <span className="pointer-events-none absolute right-4 top-1/2 -translate-y-1/2 text-xs text-slate-500">
                        {field.unit.split(" ")[0]}
                      </span>
                    </div>

                    <p className="mt-2 text-[10px] text-slate-600">
                      Unit: {field.unit}
                    </p>
                  </div>
                ))}
              </div>
            </div>

            {/* Status Messages */}
            {message && (
              <div className="rounded-xl border border-emerald-400/20 bg-emerald-400/10 p-4 text-sm text-emerald-300">
                ✓ {message}
                <p className="mt-1 text-xs text-emerald-200/70">
                  Machine details and all five sensor readings
                  have been saved in PostgreSQL.
                </p>
              </div>
            )}

            {error && (
              <div className="rounded-xl border border-red-400/20 bg-red-400/10 p-4 text-sm text-red-300">
                {error}
              </div>
            )}

            {/* Buttons */}
            <div className="flex flex-wrap gap-3 border-t border-white/[0.06] pt-6">

              <button
                type="submit"
                disabled={loading}
                className="rounded-xl bg-gradient-to-r from-cyan-400 to-blue-500 px-6 py-3 text-sm font-bold text-slate-950 shadow-lg shadow-cyan-500/10 transition hover:-translate-y-0.5 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {loading ? "Analyzing Machine..." : "Generate AI Prediction →"}
              </button>

              <button
                type="button"
                onClick={resetForm}
                className="rounded-xl border border-white/10 px-6 py-3 text-sm font-medium text-slate-400 transition hover:bg-white/5 hover:text-white"
              >
                Reset
              </button>

            </div>
          </form>
        </section>

        {/* Right Panel */}
        <aside className="space-y-5">

          <div className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-6">
            <h3 className="font-bold">Input Summary</h3>

            <p className="mt-1 text-xs text-slate-500">
              Current machine configuration
            </p>

            <div className="mt-6 space-y-4">

              <div className="flex items-center justify-between gap-3">
                <span className="text-xs text-slate-400">Machine Code</span>
                <span className="text-sm font-semibold text-cyan-300">
                  {values.machineCode || "--"}
                </span>
              </div>

              <div className="flex items-center justify-between gap-3">
                <span className="text-xs text-slate-400">Machine Type</span>
                <span className="rounded-lg bg-cyan-400/10 px-3 py-1.5 text-xs font-semibold text-cyan-300">
                  Type {values.machineType}
                </span>
              </div>

              {fields.map((field) => (
                <div
                  key={field.name}
                  className="flex items-center justify-between gap-3 border-b border-white/[0.05] pb-3"
                >
                  <span className="text-xs text-slate-400">
                    {field.label}
                  </span>

                  <span className="text-sm font-semibold text-white">
                    {values[field.name] || "--"}
                  </span>
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-2xl border border-blue-400/10 bg-blue-500/[0.05] p-5">
            <p className="text-xs font-semibold text-emerald-300">
              ✓ AI Prediction Connected
            </p>

            <p className="mt-2 text-[11px] leading-5 text-slate-400">
              Random Forest and Local Outlier Factor models are connected
              through the Python ML service. Real predictions are generated
              and stored in PostgreSQL.
            </p>
          </div>
        </aside>
      </div>

      {/* Registered Machines */}
      <section className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-6">

        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="font-bold">Registered Machines</h2>
            <p className="mt-1 text-xs text-slate-500">
              Machine records retrieved from PostgreSQL
            </p>
          </div>

          <span className="rounded-lg bg-cyan-400/10 px-3 py-2 text-xs font-semibold text-cyan-300">
            {machines.length} MACHINES
          </span>
        </div>

        <div className="mt-5 space-y-3">

          {machines.length === 0 ? (
            <p className="py-6 text-center text-sm text-slate-500">
              No machines registered yet.
            </p>
          ) : (
            machines.map((machine) => (
              <div
                key={machine.machine_id}
                className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-white/[0.06] bg-[#0b1425] p-4"
              >
                <div>
                  <p className="font-semibold text-white">
                    {machine.machine_name || "Unnamed Machine"}
                  </p>

                  <p className="mt-1 text-xs text-slate-500">
                    {machine.machine_code}
                  </p>
                </div>

                <div className="flex items-center gap-3">
                  <span className="rounded-lg bg-cyan-400/10 px-3 py-2 text-xs font-semibold text-cyan-300">
                    Type {machine.machine_type}
                  </span>

                  <span className="text-xs text-slate-500">
                    ID: {machine.machine_id}
                  </span>
                </div>
              </div>
            ))
          )}

        </div>
      </section>
{/* Real AI Prediction Results */}
{submitted && predictionResult && (
  <section className="rounded-2xl border border-cyan-400/20 bg-cyan-400/[0.04] p-6">

    <h3 className="text-xl font-bold text-cyan-300">
      AI Prediction Results
    </h3>

    <p className="mt-2 text-sm text-slate-400">
      Results generated using your trained Random Forest and
      Local Outlier Factor models.
    </p>

    <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">

      <div className="rounded-xl border border-white/10 bg-[#101a2c] p-5">
        <p className="text-xs text-slate-400">
          Failure Probability
        </p>
        <p className="mt-3 text-3xl font-bold text-cyan-300">
          {predictionResult.failure_probability}%
        </p>
      </div>

      <div className="rounded-xl border border-white/10 bg-[#101a2c] p-5">
        <p className="text-xs text-slate-400">
          Failure Risk
        </p>
        <p className="mt-3 text-2xl font-bold text-white">
          {predictionResult.failure_risk}
        </p>
      </div>

      <div className="rounded-xl border border-white/10 bg-[#101a2c] p-5">
        <p className="text-xs text-slate-400">
          Anomaly Score
        </p>
        <p className="mt-3 text-3xl font-bold text-blue-300">
          {predictionResult.anomaly_score}
        </p>
      </div>

      <div className="rounded-xl border border-white/10 bg-[#101a2c] p-5">
        <p className="text-xs text-slate-400">
          Anomaly Status
        </p>
        <p className="mt-3 text-2xl font-bold text-white">
          {predictionResult.anomaly_status}
        </p>
      </div>

      <div className="rounded-xl border border-cyan-400/20 bg-[#101a2c] p-5 sm:col-span-2">
        <p className="text-xs text-slate-400">
          Combined Machine Condition
        </p>
        <p className="mt-3 text-2xl font-bold text-cyan-300">
          {predictionResult.machine_condition}
        </p>
      </div>

    </div>

    <p className="mt-5 text-xs text-slate-500">
      These results are generated by the trained ML models.
      Risk categories are initial display rules, not validated
      operational maintenance thresholds.
    </p>

  </section>
)}
</div>
  );
}

export default MachineMonitoring;
