import React from "react";
import "./WeeklyListeningChart.css"

import { BarChart, XAxis, YAxis, Tooltip, Bar } from 'recharts';

const dummyData = [
  { x: "Mon", y: 246 },
  { x: "Tue", y: 80 },
  { x: "Wed", y: 35 },
  { x: "Thu", y: 182 },
  { x: "Fri", y: 67 },
  { x: "Sat", y: 10 },
  { x: "Sun", y: 145 },
]

export default function WeeklyListeningChart() {
  return (
    <BarChart
      style={{ width: '100%', maxWidth: '700px', aspectRatio: '1.618' }}
      responsive
      data={dummyData}
      layout="vertical"
      margin={{
        top: 5,
        right: 0,
        left: 0,
        bottom: 5
      }}
    >
      <XAxis type="number" />
      <YAxis dataKey="x" type="category" width='auto'/>
      <Tooltip />
      <Bar dataKey='y' fill="#82ca9d" activeBar={{ fill: '#B79FFF' }} radius={[0, 10, 10, 0]} />
    </BarChart>
  );
}