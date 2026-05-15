import { Link } from 'react-router-dom';

const GATES = [
  { num: 1, letter: 'O', label: 'Opportunity', short: 'Qualification' },
  { num: 2, letter: 'A', label: 'Architecture', short: 'Blueprint' },
  { num: 3, letter: 'S', label: 'Safety', short: 'Governance' },
  { num: 4, letter: 'I', label: 'Intelligence', short: 'Design' },
  { num: 5, letter: 'S', label: 'Simulation', short: 'Testing' },
  { num: 6, letter: 'C', label: 'Continuous', short: 'Optimization' },
];

export default function GateProgress({ ucId, currentGate, completedGates = [] }) {
  return (
    <div className="flex items-center gap-1 overflow-x-auto pb-2">
      {GATES.map((g, i) => {
        const done = completedGates.includes(g.num);
        const active = currentGate === g.num;
        const locked = g.num > (Math.max(...completedGates, 0) + 1);
        return (
          <div key={g.num} className="flex items-center gap-1 flex-shrink-0">
            {i > 0 && (
              <div className={`h-0.5 w-6 ${done ? 'bg-indigo-500' : 'bg-slate-200'}`} />
            )}
            <Link
              to={locked ? '#' : `/usecase/${ucId}/gate/${g.num}`}
              className={`flex flex-col items-center w-20 group ${locked ? 'pointer-events-none opacity-40' : ''}`}
            >
              <div className={`w-9 h-9 rounded-full flex items-center justify-center font-bold text-sm transition-all
                ${done ? 'bg-indigo-600 text-white' :
                  active ? 'bg-indigo-100 text-indigo-700 ring-2 ring-indigo-500' :
                  'bg-slate-100 text-slate-400 group-hover:bg-slate-200'}`}>
                {done ? '✓' : g.letter}
              </div>
              <span className={`text-[10px] mt-1 text-center leading-tight
                ${active ? 'text-indigo-700 font-semibold' : 'text-slate-500'}`}>
                {g.label}
              </span>
            </Link>
          </div>
        );
      })}
    </div>
  );
}

export { GATES };
