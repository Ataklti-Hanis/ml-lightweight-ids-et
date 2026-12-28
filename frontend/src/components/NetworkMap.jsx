const NODES = [
  { x: 200, y: 45, label: "Flow file" },
  { x: 335, y: 150, label: "Database" },
  { x: 280, y: 265, label: "Alerts" },
  { x: 120, y: 265, label: "Reviewer" },
  { x: 65, y: 150, label: "Reports" },
];

export default function NetworkMap() {
  return (
    <svg className="map" viewBox="0 0 400 320" role="img"
         aria-label="Flow files are checked by the model and become alerts and reports">
      {NODES.map((n) => (
        <g key={n.label}>
          <line x1="200" y1="160" x2={n.x} y2={n.y} />
          <circle className="node" cx={n.x} cy={n.y} r="24" />
          <circle className="dot" cx={n.x} cy={n.y} r="6" />
          <text x={n.x} y={n.y + 42}>{n.label}</text>
        </g>
      ))}
      <circle className="node core" cx="200" cy="160" r="34" />
      <text className="core-text" x="200" y="165">Model</text>
    </svg>
  );
}