import React, { useEffect, useState } from 'react';
import { useLanguage } from '../../context/LanguageContext';
import RunCard from '../../components/runs/RunCard';
import RunForm from './RunForm';
import { api } from '../../lib/api';
import type { Run } from '../../types/api';
import { Play, Search, Activity, RefreshCw } from 'lucide-react';
import { RootProvider } from '../../context/RootProvider';

const RunsOverviewInner = () => {
    const { t } = useLanguage();
    const [runs, setRuns] = useState<Run[]>([]);
    const [loading, setLoading] = useState(true);
    const [search, setSearch] = useState('');
    const [showForm, setShowForm] = useState(false);

    const fetchRuns = async () => {
        setLoading(true);
        try {
            const data = await api.getRuns();
            setRuns(data);
        } catch (error) {
            console.error("Failed to fetch runs", error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchRuns();
        const interval = setInterval(() => {
            if (runs.some(r => r.status === 'running')) {
                fetchRuns();
            }
        }, 5000);
        return () => clearInterval(interval);
    }, [runs.some(r => r.status === 'running')]);

    const filteredRuns = runs.filter(r =>
        r.id.includes(search) || r.dataset.toLowerCase().includes(search.toLowerCase())
    );

    return (
        <div className="space-y-8 animate-fade-in">
            <header className="flex flex-col md:flex-row justify-between items-start md:items-end gap-6">
                <div>
                    <h1 className="text-4xl font-bold font-heading mb-2 tracking-tight">Benchmark Runs</h1>
                    <p className="text-muted-foreground italic">Track execution progress, costs and success metrics.</p>
                </div>
                <button
                    onClick={() => setShowForm(true)}
                    className="bg-primary text-primary-foreground px-8 py-3 rounded-xl font-bold shadow-lg shadow-primary/20 hover:scale-105 transition-transform flex items-center gap-2"
                >
                    <Play className="w-5 h-5 fill-current" />
                    Create New Run
                </button>
            </header>

            <div className="flex flex-col md:flex-row gap-4 items-center justify-between">
                <div className="relative w-full md:max-w-md group">
                    <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground group-focus-within:text-primary transition-colors" />
                    <input
                        type="text"
                        placeholder="Search by ID or dataset..."
                        value={search}
                        onChange={(e) => setSearch(e.target.value)}
                        className="w-full pl-12 pr-4 py-3 bg-card/40 border border-border/40 rounded-2xl focus:ring-2 focus:ring-primary/20 focus:border-primary outline-none transition-all placeholder:text-muted-foreground/50"
                    />
                </div>
                <div className="flex items-center gap-3">
                    <button
                        onClick={fetchRuns}
                        className="p-3 bg-card/40 border border-border/40 rounded-xl hover:bg-card/60 transition-colors text-muted-foreground"
                    >
                        <RefreshCw className={`w-5 h-5 ${loading ? 'animate-spin' : ''}`} />
                    </button>
                </div>
            </div>

            {loading ? (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {[1, 2, 3].map(i => (
                        <div key={i} className="glass bg-card/20 h-[280px] rounded-2xl animate-pulse" />
                    ))}
                </div>
            ) : filteredRuns.length > 0 ? (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {filteredRuns.map(run => (
                        <RunCard key={run.id} run={run} />
                    ))}
                </div>
            ) : (
                <div className="glass bg-card/20 p-20 rounded-3xl text-center space-y-4">
                    <div className="w-16 h-16 bg-muted/20 rounded-2xl flex items-center justify-center mx-auto text-muted-foreground">
                        <Activity className="w-8 h-8" />
                    </div>
                    <div>
                        <h3 className="text-xl font-bold">No runs found</h3>
                        <p className="text-muted-foreground">Launch your first benchmark to start collecting data.</p>
                    </div>
                </div>
            )}

            {showForm && (
                <RunForm
                    onSuccess={() => {
                        setShowForm(false);
                        fetchRuns();
                    }}
                    onCancel={() => setShowForm(false)}
                />
            )}
        </div>
    );
};

const RunsOverview = () => (
    <RootProvider>
        <RunsOverviewInner />
    </RootProvider>
);

export default RunsOverview;
