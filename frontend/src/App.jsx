
import { useEffect, useMemo, useState } from "react";

import MachineMonitoring from "./pages/MachineMonitoring";
import Predictions from "./pages/Predictions";
import AnomalyDetection from "./pages/AnomalyDetection";
import PredictionHistory from "./pages/PredictionHistory";

import {
  checkBackendHealth,
  getAllMachines,
  getPredictionHistory,
} from "./services/api";

// Sidebar navigation
const navItems = [
  ["▦", "Dashboard"],
  ["◈", "Machine Monitoring"],
  ["⌁", "Predictions"],
  ["◎", "Anomaly Detection"],
  ["◷", "History"],
];

// Sensor information
const sensorDefinitions = [
  {
    name: "Air Temperature",
    field: "air_temperature",
    unit: "K",
    icon: "🌡️",
    description: "Temperature",
  },
  {
    name: "Process Temperature",
    field: "process_temperature",
    unit: "K",
    icon: "🔥",
    description: "Thermal process",
  },
  {
    name: "Rotational Speed",
    field: "rotational_speed",
    unit: "RPM",
    icon: "⚙️",
    description: "Motor speed",
  },
  {
    name: "Torque",
    field: "torque",
    unit: "Nm",
    icon: "🔩",
    description: "Load measurement",
  },
  {
    name: "Tool Wear",
    field: "tool_wear",
    unit: "min",
    icon: "🛠️",
    description: "Tool usage",
  },
];

// Get machine ID from different possible API field names
function getMachineId(item) {
  return String(
    item.machine_id ?? item.id ?? item.machine_code ?? ""
  );
}

// Get latest date from a prediction record
function getRecordDate(record) {
  return (
    record.created_at ??
    record.prediction_date ??
    record.createdAt ??
    record.timestamp ??
    null
  );
}

// Format date and time
function formatDateTime(dateValue) {
  if (!dateValue) return "Date unavailable";

  const date = new Date(dateValue);

  if (Number.isNaN(date.getTime())) {
    return "Date unavailable";
  }

  return date.toLocaleString();
}

// Format sensor values
function formatSensorValue(value) {
  if (value === null || value === undefined || value === "") {
    return "--";
  }

  const number = Number(value);

  return Number.isNaN(number) ? value : number.toFixed(2);
}

function App() {
  const [activePage, setActivePage] = useState("Dashboard");

  const [machines, setMachines] = useState([]);
  const [history, setHistory] = useState([]);

  const [dashboardLoading, setDashboardLoading] = useState(true);
  const [dashboardError, setDashboardError] = useState("");

  // Fetch actual backend data
  const loadDashboardData = async () => {
    try {
      setDashboardLoading(true);
      setDashboardError("");

      const [machineData, predictionData] = await Promise.all([
        getAllMachines(),
        getPredictionHistory(),
      ]);

      setMachines(
        Array.isArray(machineData)
          ? machineData
          : machineData.machines || []
      );

      setHistory(
        Array.isArray(predictionData)
          ? predictionData
          : predictionData.history || []
      );

      console.log("Dashboard data loaded successfully.");
    } catch (error) {
      console.error("Dashboard loading error:", error);

      setDashboardError(
        error.message || "Unable to load dashboard data."
      );
    } finally {
      setDashboardLoading(false);
    }
  };

  useEffect(() => {
    checkBackendHealth()
      .then((data) => console.log("Backend Connected:", data))
      .catch(() => console.log("Backend Connection Failed"));

    loadDashboardData();
  }, []);

  // Sort predictions from newest to oldest
  const sortedHistory = useMemo(() => {
    return [...history].sort((a, b) => {
      const dateA = new Date(getRecordDate(a) || 0).getTime();
      const dateB = new Date(getRecordDate(b) || 0).getTime();

      return dateB - dateA;
    });
  }, [history]);

  // Keep only the latest prediction for each machine
  const latestPredictions = useMemo(() => {
    const latestMap = new Map();

    sortedHistory.forEach((record) => {
      const key = getMachineId(record);

      if (key && !latestMap.has(key)) {
        latestMap.set(key, record);
      }
    });

    return latestMap;
  }, [sortedHistory]);

  // Match registered machines with their latest prediction
  const machineOverview = useMemo(() => {
    return machines.map((machine) => {
      const machineId = getMachineId(machine);

      const prediction =
        latestPredictions.get(machineId) ||
        latestPredictions.get(String(machine.machine_code ?? ""));

      const risk = String(
        prediction?.risk_level ??
        prediction?.failure_risk ??
        "Unknown"
      ).toLowerCase();

      const anomalyStatus = String(
        prediction?.anomaly_status ?? "Unknown"
      ).toLowerCase();

      const condition = String(
        prediction?.combined_condition ?? ""
      ).toLowerCase();

      let status = "Awaiting Prediction";
      let statusColor = "slate";

      if (prediction) {
        if (
          condition === "no strong warning" &&
          risk === "low" &&
          anomalyStatus === "normal"
        ) {
          status = "Operational";
          statusColor = "emerald";
        } else {
          status = "Inspection Required";
          statusColor = "amber";
        }
      }

      return {
        ...machine,
        prediction,
        risk,
        anomalyStatus,
        status,
        statusColor,
        probability: Number(
          prediction?.failure_probability ?? 0
        ),
      };
    });
  }, [machines, latestPredictions]);

  // Dashboard statistics
  const totalMachines = machines.length;

  const totalPredictions = history.length;

  const operationalMachines = machineOverview.filter(
    (machine) => machine.status === "Operational"
  ).length;

  const inspectionRequired = machineOverview.filter(
    (machine) => machine.status === "Inspection Required"
  ).length;

  const predictionsToday = history.filter((record) => {
    const recordDate = getRecordDate(record);

    if (!recordDate) return false;

    const date = new Date(recordDate);

    if (Number.isNaN(date.getTime())) return false;

    return date.toDateString() === new Date().toDateString();
  }).length;

  // Actual risk distribution using latest prediction per machine
  const riskCounts = useMemo(() => {
    return {
      low: machineOverview.filter(
        (machine) => machine.prediction && machine.risk === "low"
      ).length,

      medium: machineOverview.filter(
        (machine) => machine.prediction && machine.risk === "medium"
      ).length,

      high: machineOverview.filter(
        (machine) => machine.prediction && machine.risk === "high"
      ).length,
    };
  }, [machineOverview]);

  const machinesWithPredictions =
    riskCounts.low + riskCounts.medium + riskCounts.high;

  const lowPercentage =
    machinesWithPredictions > 0
      ? (riskCounts.low / machinesWithPredictions) * 100
      : 0;

  const mediumPercentage =
    machinesWithPredictions > 0
      ? (riskCounts.medium / machinesWithPredictions) * 100
      : 0;

  const highPercentage =
    machinesWithPredictions > 0
      ? (riskCounts.high / machinesWithPredictions) * 100
      : 0;

  const riskChartBackground =
    machinesWithPredictions > 0
      ? `conic-gradient(
          #34d399 0% ${lowPercentage}%,
          #fbbf24 ${lowPercentage}% ${lowPercentage + mediumPercentage}%,
          #fb7185 ${lowPercentage + mediumPercentage}% 100%
        )`
      : "#334155";

  // Latest available sensor reading
  const latestSensorRecord = sortedHistory[0];

  const sensorData = sensorDefinitions.map((sensor) => ({
    ...sensor,
    value: latestSensorRecord
      ? latestSensorRecord[sensor.field]
      : null,
  }));

  // Recent prediction activity
  const recentActivity = sortedHistory.slice(0, 5).map((record, index) => {
    const risk = String(
      record.risk_level ?? record.failure_risk ?? "Unknown"
    );

    const anomaly = String(
      record.anomaly_status ?? "Unknown"
    );

    const machineName =
      record.machine_name ??
      record.machine_code ??
      `Machine ${record.machine_id ?? ""}`;

    const isWarning =
      risk.toLowerCase() !== "low" ||
      anomaly.toLowerCase() === "anomalous";

    return {
      id: record.prediction_id ?? record.id ?? index,
      title: `${machineName} prediction generated`,
      description: `Risk: ${risk} | Anomaly: ${anomaly}`,
      time: formatDateTime(getRecordDate(record)),
      type: isWarning ? "warning" : "success",
    };
  });

  // Navigation helper
  const navigateTo = (page) => {
    setActivePage(page);
  };

  return (
    <div className="min-h-screen bg-[#080e1c] text-slate-100">
      <div className="flex min-h-screen">

        {/* SIDEBAR */}
        <aside className="hidden w-64 shrink-0 flex-col border-r border-white/5 bg-[#0b1425] px-5 py-7 lg:flex">

          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br from-cyan-400 to-blue-600 text-xl font-black text-[#07111e] shadow-lg shadow-cyan-500/20">
              M
            </div>

            <div>
              <h1 className="text-lg font-bold tracking-tight">
                MachineGuard<span className="text-cyan-400"> AI</span>
              </h1>

              <p className="text-[10px] tracking-[2px] text-slate-500">
                INTELLIGENT INDUSTRY
              </p>
            </div>
          </div>

          <div className="mt-12">
            <p className="mb-4 px-3 text-[10px] font-bold tracking-[2px] text-slate-600">
              WORKSPACE
            </p>

            <nav className="space-y-2">
              {navItems.map(([icon, name], index) => (
                <button
                  key={name}
                  onClick={() => navigateTo(name)}
                  className={`flex w-full items-center gap-3 rounded-xl px-4 py-3 text-left text-sm transition ${
                    activePage === name
                      ? "border border-cyan-400/20 bg-gradient-to-r from-cyan-500/20 to-blue-500/5 text-cyan-300 shadow-lg shadow-cyan-950/20"
                      : "text-slate-400 hover:bg-white/5 hover:text-white"
                  }`}
                >
                  <span className="text-lg">{icon}</span>
                  {name}

                  {index === 0 && (
                    <span className="ml-auto h-2 w-2 rounded-full bg-cyan-400" />
                  )}
                </button>
              ))}
            </nav>
          </div>

          <div className="mt-auto rounded-2xl border border-cyan-400/10 bg-gradient-to-br from-cyan-500/10 to-blue-500/5 p-4">
            <div className="flex items-center gap-2">
              <span className="h-2 w-2 animate-pulse rounded-full bg-emerald-400" />

              <span className="text-xs font-semibold text-emerald-300">
                SYSTEM ONLINE
              </span>
            </div>

            <p className="mt-3 text-xs leading-5 text-slate-400">
              MachineGuard AI is connected to the backend and prediction
              services.
            </p>

            <div className="mt-4 h-1 overflow-hidden rounded-full bg-slate-800">
              <div className="h-full w-full rounded-full bg-gradient-to-r from-cyan-400 to-blue-500" />
            </div>
          </div>

          <div className="mt-6 flex items-center gap-3 border-t border-white/5 pt-5">
            <div className="flex h-10 w-10 items-center justify-center rounded-full bg-slate-700 font-bold text-cyan-300">
              A
            </div>

            <div>
              <p className="text-sm font-semibold">Administrator</p>
              <p className="text-xs text-slate-500">System Manager</p>
            </div>

            <span className="ml-auto text-slate-500">⋯</span>
          </div>
        </aside>

        {/* MAIN AREA */}
        <main className="min-w-0 flex-1">

          {/* TOPBAR */}
          <header className="sticky top-0 z-10 flex flex-wrap items-center justify-between gap-4 border-b border-white/5 bg-[#080e1c]/90 px-5 py-4 backdrop-blur-xl md:px-8">

            <div>
              <p className="text-xs text-slate-500">
                Workspace / {activePage}
              </p>

              <h2 className="mt-1 text-xl font-bold tracking-tight">
                {activePage === "Dashboard"
                  ? "Dashboard Overview"
                  : activePage}
              </h2>
            </div>

            <div className="flex items-center gap-3">
              <button
                onClick={loadDashboardData}
                className="rounded-xl border border-white/10 bg-white/[0.03] px-4 py-2 text-xs text-cyan-300 transition hover:bg-white/10"
              >
                ↻ Refresh Data
              </button>

              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-cyan-400 to-blue-600 font-bold text-slate-950">
                A
              </div>
            </div>
          </header>

          {/* PAGE CONTENT */}
          {activePage === "Machine Monitoring" ? (
            <MachineMonitoring />
          ) : activePage === "Predictions" ? (
            <Predictions />
          ) : activePage === "Anomaly Detection" ? (
            <AnomalyDetection />
          ) : activePage === "History" ? (
            <PredictionHistory />
          ) : (

            <div className="mx-auto max-w-[1500px] space-y-8 p-5 md:p-8">

              {/* LOADING AND ERROR */}
              {dashboardLoading && (
                <div className="rounded-xl border border-cyan-400/20 bg-cyan-400/5 p-4 text-sm text-cyan-300">
                  Loading dashboard data from the backend...
                </div>
              )}

              {dashboardError && (
                <div className="rounded-xl border border-rose-400/20 bg-rose-400/5 p-4 text-sm text-rose-300">
                  {dashboardError}

                  <button
                    onClick={loadDashboardData}
                    className="ml-3 underline"
                  >
                    Try Again
                  </button>
                </div>
              )}

              {/* WELCOME SECTION */}
              <section className="relative overflow-hidden rounded-3xl border border-cyan-400/10 bg-gradient-to-r from-[#102b42] via-[#102239] to-[#111a32] p-7 md:p-9">

                <div className="pointer-events-none absolute -right-16 -top-32 h-80 w-80 rounded-full bg-cyan-400/10 blur-3xl" />

                <div className="pointer-events-none absolute bottom-[-100px] right-1/3 h-56 w-56 rounded-full bg-blue-500/10 blur-3xl" />

                <div className="relative z-10 max-w-2xl">
                  <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-cyan-300/20 bg-cyan-300/10 px-3 py-1.5 text-[10px] font-bold tracking-widest text-cyan-300">
                    <span className="h-1.5 w-1.5 rounded-full bg-cyan-300" />
                    AI POWERED MONITORING
                  </div>

                  <h2 className="text-3xl font-bold leading-tight md:text-4xl">
                    Predict problems.
                    <br />

                    <span className="bg-gradient-to-r from-cyan-300 to-blue-400 bg-clip-text text-transparent">
                      Prevent machine failures.
                    </span>
                  </h2>

                  <p className="mt-4 max-w-xl text-sm leading-6 text-slate-400">
                    Monitor machine conditions, detect unusual operating
                    patterns, and identify potential failure risks using
                    intelligent machine learning.
                  </p>

                  <button
                    onClick={() => navigateTo("Machine Monitoring")}
                    className="mt-7 rounded-xl bg-gradient-to-r from-cyan-400 to-blue-500 px-6 py-3 text-sm font-bold text-slate-950 shadow-lg shadow-cyan-500/20 transition hover:-translate-y-0.5 hover:shadow-cyan-500/40"
                  >
                    Explore Monitoring &nbsp; →
                  </button>
                </div>

                <div className="pointer-events-none absolute bottom-0 right-8 hidden h-full items-center opacity-20 xl:flex">
                  <div className="text-[190px]">⚙</div>
                </div>
              </section>

              {/* KPI CARDS */}
              <section>
                <div className="mb-4">
                  <h3 className="font-bold">System Overview</h3>

                  <p className="mt-1 text-xs text-slate-500">
                    Live machine fleet summary
                  </p>
                </div>

                <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

                  {[
                    {
                      label: "Total Machines",
                      value: totalMachines,
                      icon: "▦",
                      note: "Registered machines",
                      color: "cyan",
                    },
                    {
                      label: "Operational",
                      value: operationalMachines,
                      icon: "✓",
                      note: "Low risk and normal",
                      color: "emerald",
                    },
                    {
                      label: "Inspection Required",
                      value: inspectionRequired,
                      icon: "⚠",
                      note: "Review recommended",
                      color: "amber",
                    },
                    {
                      label: "Predictions Today",
                      value: predictionsToday,
                      icon: "⌁",
                      note: `${totalPredictions} total predictions`,
                      color: "blue",
                    },
                  ].map((item) => {
                    const colorClasses = {
                      cyan: "bg-cyan-400/10 text-cyan-300",
                      emerald: "bg-emerald-400/10 text-emerald-300",
                      amber: "bg-amber-400/10 text-amber-300",
                      blue: "bg-blue-400/10 text-blue-300",
                    };

                    return (
                      <div
                        key={item.label}
                        className="group rounded-2xl border border-white/[0.07] bg-[#101a2c] p-5 transition hover:-translate-y-1 hover:border-cyan-400/30"
                      >
                        <div className="flex items-center justify-between">
                          <p className="text-xs font-medium text-slate-400">
                            {item.label}
                          </p>

                          <span
                            className={`flex h-10 w-10 items-center justify-center rounded-xl text-lg ${colorClasses[item.color]}`}
                          >
                            {item.icon}
                          </span>
                        </div>

                        <h3 className="mt-5 text-3xl font-bold tracking-tight">
                          {dashboardLoading ? "--" : item.value}
                        </h3>

                        <p className="mt-2 text-xs text-slate-500">
                          {item.note}
                        </p>
                      </div>
                    );
                  })}

                </div>
              </section>

              {/* MACHINE TABLE + RISK PANEL */}
              <section className="grid gap-6 xl:grid-cols-3">

                {/* MACHINE TABLE */}
                <div className="overflow-hidden rounded-2xl border border-white/[0.07] bg-[#101a2c] xl:col-span-2">

                  <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.06] p-5">
                    <div>
                      <h3 className="font-bold">Machine Health Monitor</h3>

                      <p className="mt-1 text-xs text-slate-500">
                        Latest prediction for each registered machine
                      </p>
                    </div>

                    <button
                      onClick={() => navigateTo("Machine Monitoring")}
                      className="rounded-lg border border-white/10 px-3 py-2 text-xs text-cyan-300 hover:bg-white/5"
                    >
                      View All →
                    </button>
                  </div>

                  <div className="overflow-x-auto">
                    <table className="w-full min-w-[540px] text-left text-sm">

                      <thead className="bg-white/[0.02] text-[10px] uppercase tracking-wider text-slate-500">
                        <tr>
                          <th className="px-5 py-4">Machine</th>
                          <th className="px-5 py-4">Status</th>
                          <th className="px-5 py-4">Risk</th>
                          <th className="px-5 py-4">Failure Probability</th>
                        </tr>
                      </thead>

                      <tbody>
                        {machineOverview.map((machine) => (
                          <tr
                            key={getMachineId(machine)}
                            className="border-t border-white/[0.05] hover:bg-white/[0.02]"
                          >
                            <td className="px-5 py-5">
                              <p className="font-semibold">
                                {machine.machine_name ?? machine.name ?? "Unnamed Machine"}
                              </p>

                              <p className="mt-1 text-xs text-slate-500">
                                {machine.machine_code ?? machine.machine_id}
                              </p>
                            </td>

                            <td className="px-5 py-5">
                              <span
                                className={`rounded-full px-3 py-1.5 text-[10px] font-semibold ${
                                  machine.statusColor === "emerald"
                                    ? "bg-emerald-400/10 text-emerald-300"
                                    : machine.statusColor === "amber"
                                    ? "bg-amber-400/10 text-amber-300"
                                    : "bg-slate-400/10 text-slate-300"
                                }`}
                              >
                                {machine.status}
                              </span>
                            </td>

                            <td className="px-5 py-5 text-xs capitalize text-slate-300">
                              {machine.prediction ? machine.risk : "--"}
                            </td>

                            <td className="px-5 py-5">
                              {machine.prediction ? (
                                <div className="flex items-center gap-3">
                                  <div className="h-1.5 w-20 overflow-hidden rounded-full bg-slate-700">
                                    <div
                                      className={`h-full rounded-full ${
                                        machine.risk === "high"
                                          ? "bg-rose-400"
                                          : machine.risk === "medium"
                                          ? "bg-amber-400"
                                          : "bg-emerald-400"
                                      }`}
                                      style={{
                                        width: `${Math.min(
                                          100,
                                          Math.max(0, machine.probability)
                                        )}%`,
                                      }}
                                    />
                                  </div>

                                  <span className="text-xs text-slate-400">
                                    {machine.probability.toFixed(2)}%
                                  </span>
                                </div>
                              ) : (
                                <span className="text-xs text-slate-500">
                                  No prediction
                                </span>
                              )}
                            </td>
                          </tr>
                        ))}

                        {!dashboardLoading && machineOverview.length === 0 && (
                          <tr>
                            <td
                              colSpan="4"
                              className="px-5 py-10 text-center text-sm text-slate-500"
                            >
                              No registered machines found.
                            </td>
                          </tr>
                        )}
                      </tbody>
                    </table>
                  </div>
                </div>

                {/* RISK PANEL */}
                <div className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-6">

                  <h3 className="font-bold">AI Risk Analysis</h3>

                  <p className="mt-1 text-xs text-slate-500">
                    Latest prediction risk distribution
                  </p>

                  <div className="my-8 flex justify-center">
                    <div
                      className="relative flex h-44 w-44 items-center justify-center rounded-full"
                      style={{
                        background: riskChartBackground,
                      }}
                    >
                      <div className="flex h-32 w-32 flex-col items-center justify-center rounded-full bg-[#101a2c]">
                        <span className="text-3xl font-bold">
                          {machinesWithPredictions}
                        </span>

                        <span className="mt-1 text-[10px] text-slate-500">
                          ANALYZED
                        </span>
                      </div>
                    </div>
                  </div>

                  <div className="space-y-4">

                    {[
                      {
                        label: "Low Risk",
                        value: riskCounts.low,
                        dot: "bg-emerald-400",
                        text: "text-emerald-300",
                      },
                      {
                        label: "Medium Risk",
                        value: riskCounts.medium,
                        dot: "bg-amber-400",
                        text: "text-amber-300",
                      },
                      {
                        label: "High Risk",
                        value: riskCounts.high,
                        dot: "bg-rose-400",
                        text: "text-rose-300",
                      },
                    ].map((item) => (
                      <div
                        key={item.label}
                        className="flex items-center justify-between"
                      >
                        <div className="flex items-center gap-3">
                          <span
                            className={`h-2.5 w-2.5 rounded-full ${item.dot}`}
                          />

                          <span className="text-xs text-slate-400">
                            {item.label}
                          </span>
                        </div>

                        <span className={`text-sm font-bold ${item.text}`}>
                          {item.value}
                        </span>
                      </div>
                    ))}

                  </div>

                  {machinesWithPredictions === 0 && (
                    <p className="mt-5 text-center text-xs text-slate-500">
                      Generate predictions to see risk distribution.
                    </p>
                  )}
                </div>
              </section>

              {/* SENSOR CARDS */}
              <section>

                <div className="mb-4">
                  <h3 className="font-bold">Sensor Intelligence</h3>

                  <p className="mt-1 text-xs text-slate-500">
                    Latest available sensor readings from prediction history
                  </p>
                </div>

                <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">

                  {sensorData.map((sensor, index) => (
                    <div
                      key={sensor.name}
                      className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-5 transition hover:border-cyan-400/30"
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-xl">{sensor.icon}</span>

                        <span className="text-[10px] text-slate-600">
                          0{index + 1}
                        </span>
                      </div>

                      <p className="mt-5 min-h-8 text-xs leading-5 text-slate-400">
                        {sensor.name}
                      </p>

                      <p className="mt-2 text-2xl font-bold text-white">
                        {formatSensorValue(sensor.value)}

                        <span className="ml-1 text-xs font-normal text-cyan-300">
                          {sensor.unit}
                        </span>
                      </p>

                      <p className="mt-2 text-[10px] text-slate-600">
                        {sensor.description}
                      </p>
                    </div>
                  ))}

                </div>

                <p className="mt-3 text-[10px] text-slate-600">
                  {latestSensorRecord
                    ? `Latest recorded sensor reading: ${formatDateTime(
                        getRecordDate(latestSensorRecord)
                      )}`
                    : "No sensor readings available. Generate a prediction to display readings."}
                </p>
              </section>

              {/* BOTTOM PANELS */}
              <section className="grid gap-6 lg:grid-cols-2">

                {/* MODEL INFORMATION */}
                <div className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-6">

                  <h3 className="font-bold">MachineGuard AI Engine</h3>

                  <p className="mt-1 text-xs text-slate-500">
                    Two-level predictive maintenance architecture
                  </p>

                  <div className="mt-6 space-y-4">

                    <div className="rounded-xl border border-cyan-400/10 bg-cyan-400/[0.04] p-4">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-semibold text-cyan-300">
                          Level 01 · Failure Prediction
                        </span>

                        <span className="text-[10px] text-emerald-300">
                          MODEL READY
                        </span>
                      </div>

                      <p className="mt-2 text-xs leading-5 text-slate-400">
                        Random Forest classifier estimates the probability
                        of machine failure.
                      </p>
                    </div>

                    <div className="rounded-xl border border-blue-400/10 bg-blue-400/[0.04] p-4">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-semibold text-blue-300">
                          Level 02 · Anomaly Detection
                        </span>

                        <span className="text-[10px] text-emerald-300">
                          MODEL READY
                        </span>
                      </div>

                      <p className="mt-2 text-xs leading-5 text-slate-400">
                        Local Outlier Factor identifies unusual sensor
                        patterns.
                      </p>
                    </div>

                  </div>
                </div>

                {/* RECENT ACTIVITY */}
                <div className="rounded-2xl border border-white/[0.07] bg-[#101a2c] p-6">

                  <h3 className="font-bold">Recent Activity</h3>

                  <p className="mt-1 text-xs text-slate-500">
                    Latest prediction records
                  </p>

                  <div className="mt-6 space-y-5">

                    {recentActivity.map((event) => (
                      <div key={event.id} className="flex gap-4">

                        <div
                          className={`mt-1 h-2.5 w-2.5 shrink-0 rounded-full ${
                            event.type === "success"
                              ? "bg-emerald-400"
                              : "bg-amber-400"
                          }`}
                        />

                        <div className="min-w-0 flex-1">
                          <p className="text-sm text-slate-300">
                            {event.title}
                          </p>

                          <p className="mt-1 text-xs text-slate-500">
                            {event.description}
                          </p>

                          <p className="mt-1 text-[10px] text-slate-600">
                            {event.time}
                          </p>
                        </div>

                      </div>
                    ))}

                    {recentActivity.length === 0 && (
                      <p className="py-5 text-sm text-slate-500">
                        No recent activity. Generate a prediction to see
                        activity here.
                      </p>
                    )}

                  </div>
                </div>

              </section>

              {/* FOOTER */}
              <footer className="flex flex-wrap justify-between gap-3 border-t border-white/5 py-5 text-[10px] text-slate-600">
                <p>
                  © 2026 MachineGuard AI · Intelligent Predictive Maintenance
                </p>

                <p>
                  React · Tailwind CSS · Node.js · Python · PostgreSQL
                </p>
              </footer>

            </div>
          )}
        </main>
      </div>
    </div>
  );
}

export default App;
