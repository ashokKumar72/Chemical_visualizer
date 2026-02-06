import React from "react";
import { Bar } from "react-chartjs-2";
import "chart.js/auto";

function ChartView({ summary }) {
  if (!summary || !summary.type_distribution) {
    return <p>No chart data</p>;
  }

  const data = {
    labels: Object.keys(summary.type_distribution),
    datasets: [
      {
        label: "Equipment Count",
        data: Object.values(summary.type_distribution),
      },
    ],
  };

  return (
    <div style={{ width: "400px", marginTop: "30px" }}>
      <h4>Equipment Type Distribution</h4>
      <Bar data={data} />
    </div>
  );
}

export default ChartView;
