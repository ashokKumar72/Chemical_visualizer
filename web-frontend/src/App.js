import React, { useState, useEffect, useRef } from "react";
import axios from "axios";
import Chart from "chart.js/auto";

function App() {
  const [file, setFile] = useState(null);
  const [data, setData] = useState(null);
  const [summary, setSummary] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);

  const typeChartRef = useRef();
  const avgChartRef = useRef();

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      const res = await axios.get("http://127.0.0.1:8000/api/history/");
      setHistory(res.data);
    } catch (err) {
      console.error("Failed to fetch history", err);
    }
  };

  const uploadCSV = async () => {
    if (!file) return alert("Select a CSV file first");

    const formData = new FormData();
    formData.append("file", file);

    try {
      setLoading(true);
      const res = await axios.post("http://127.0.0.1:8000/api/upload/", formData);
      setData(res.data.data);
      setSummary(res.data.summary);
      fetchHistory();
    } catch (err) {
      console.error(err);
      alert("Upload failed");
    } finally {
      setLoading(false);
    }
  };

  const downloadPDF = async (id, filename) => {
    try {
      const res = await axios.get(`http://127.0.0.1:8000/api/generate_pdf/${id}/`, { responseType: "blob" });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", `${filename}_summary.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (err) {
      console.error("PDF download failed", err);
    }
  };

  useEffect(() => {
    if (!summary) return;

    // Equipment Type chart
    const typeCtx = typeChartRef.current.getContext("2d");
    new Chart(typeCtx, {
      type: "bar",
      data: {
        labels: Object.keys(summary.equipment_type_distribution || {}),
        datasets: [
          {
            label: "Count",
            data: Object.values(summary.equipment_type_distribution || {}),
            backgroundColor: "rgba(75, 192, 192, 0.6)",
          },
        ],
      },
    });

    // Average metrics chart
    const avgCtx = avgChartRef.current.getContext("2d");
    new Chart(avgCtx, {
      type: "bar",
      data: {
        labels: ["Flowrate", "Pressure", "Temperature"],
        datasets: [
          {
            label: "Average",
            data: [
              summary.avg_flowrate || 0,
              summary.avg_pressure || 0,
              summary.avg_temperature || 0,
            ],
            backgroundColor: "rgba(153, 102, 255, 0.6)",
          },
        ],
      },
    });
  }, [summary]);

  return (
    <div style={{ padding: "20px" }}>
      <h1>Chemical Equipment Visualizer</h1>

      <input type="file" accept=".csv" onChange={(e) => setFile(e.target.files[0])} />
      <br /><br />
      <button onClick={uploadCSV} disabled={loading}>{loading ? "Uploading..." : "Upload CSV"}</button>

      <div style={{ marginTop: "20px" }}>
        <h3>Last 5 Uploads</h3>
        <ul>
          {history.map((h) => (
            <li key={h.id}>
              <button onClick={() => { setSummary(h.summary); setData(null); }}>{h.filename}</button>
              <button onClick={() => downloadPDF(h.id, h.filename)} style={{ marginLeft: "10px" }}>
                Download PDF
              </button>
            </li>
          ))}
        </ul>
      </div>

      {data && data.length > 0 && (
        <div style={{ marginTop: "20px" }}>
          <h3>CSV Data</h3>
          <table border="1" cellPadding="5">
            <thead>
              <tr>{Object.keys(data[0]).map((h) => <th key={h}>{h}</th>)}</tr>
            </thead>
            <tbody>
              {data.map((row, i) => (
                <tr key={i}>{Object.keys(row).map((k) => <td key={k}>{row[k]}</td>)}</tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {summary && (
        <div style={{ marginTop: "20px" }}>
          <h3>Equipment Type Distribution</h3>
          <canvas ref={typeChartRef}></canvas>
          <h3>Average Metrics</h3>
          <canvas ref={avgChartRef}></canvas>
        </div>
      )}
    </div>
  );
}

export default App;
