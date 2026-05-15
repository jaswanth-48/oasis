import { Link } from 'react-router-dom';

export default function Navbar() {
  return (
    <nav className="bg-indigo-700 text-white px-6 py-3 flex items-center gap-4 shadow-md">
      <Link to="/" className="flex items-center gap-2">
        <span className="text-2xl font-black tracking-tight">OASIS</span>
        <span className="text-xs bg-indigo-500 px-2 py-0.5 rounded-full font-medium">
          AI Governance · Testing
        </span>
      </Link>
      <div className="ml-auto flex items-center gap-4 text-sm">
        <Link to="/" className="hover:text-indigo-200 transition-colors">Dashboard</Link>
        <span className="text-indigo-400">|</span>
        <span className="text-indigo-300 text-xs">Powered by Ollama · Free LLM</span>
      </div>
    </nav>
  );
}
