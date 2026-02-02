import React, { useEffect, useState } from 'react';
import { useLanguage } from '../../context/LanguageContext';
import StatsCard from '../../components/dashboard/StatsCard';
import RunForm from '../runs/RunForm';
import { Database, Cpu, Activity, Zap, ArrowRight, Play, AlertCircle } from 'lucide-react';
import { api } from '../../lib/api';
import type { Run } from '../../types/api';
import { RootProvider } from '../../context/RootProvider';

const DashboardContentInner = () => {
    const { t } = useLanguage();
    const [stats, setStats] = useState({
        models: 0,
        agents: 0,
        runs: 0,
        passRate: 0
    });
    const [recentRuns, setRecentRuns] = useState<Run[]>([]);
    const [loading, setLoading] = useState(true);
    const [showRunForm, setShowRunForm] = useState(false);

    const fetchData = async () => {
        try {
            const [models, agents, runs] = await Promise.all([
                api.getModels(),
                api.getAgents(),
                api.getRuns()
            ]);

            setStats({
                models: models.length,
                agents: agents.length,
                runs: runs.length,
                passRate: runs.length > 0
                    ? Math.round(runs.reduce((acc, r) => acc + (r.passed_tasks / (r.total_tasks || 1)), 0) / runs.length * 100)
                    : 0
            });

            setRecentRuns(runs.slice(0, 5));
        } catch (error) {
            console.error("Failed to fetch dashboard data", error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchData();
        const interval = setInterval(() => {
            if (recentRuns.some(r => r.status === 'running')) {
                fetchData();
            }
        }, 3000);
        return () => clearInterval(interval);
    }, [recentRuns.some(r => r.status === 'running')]);

    if (loading) {
        return (
            <div className="flex items-center justify-center min-h-[400px]">
                <div className="animate-spin w-8 h-8 border-4 border-primary border-t-transparent rounded-full"></div>
            </div>
        );
    }

    return (
        <div className="space-y-10">
            <header className="flex justify-between items-end">
                <div>
                    <h2 className="text-4xl font-bold font-heading mb-2 tracking-tight">{t('dashboard.title')}</h2>
                    <p className="text-muted-foreground">{t('dashboard.quick_stats')}</p>
                </div>
                <button
                    onClick={() => setShowRunForm(true)}
                    className="bg-primary text-primary-foreground px-6 py-3 rounded-xl font-bold shadow-lg shadow-primary/20 hover:scale-105 transition-transform flex items-center gap-2"
                >
                    <Play className="w-4 h-4 fill-current" />
                    {t('common.create')} Run
                </button>
            </header>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                <StatsCard
                    title={t('nav.models')}
                    value={stats.models}
                    icon={Database}
                    color="blue"
                    trend={{ value: 12, isPositive: true }}
                />
                <StatsCard
                    title={t('nav.agents')}
                    value={stats.agents}
                    icon={Cpu}
                    color="indigo"
                    trend={{ value: 5, isPositive: true }}
                />
                <StatsCard
                    title={t('nav.runs')}
                    value={stats.runs}
                    icon={Activity}
                    color="emerald"
                />
                <StatsCard
                    title="Avg Pass Rate"
                    value={`${stats.passRate}%`}
                    icon={Zap}
                    color="amber"
                    trend={{ value: 2, isPositive: false }}
                />
            </div>

            <section className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                <div className="lg:col-span-2 space-y-6">
                    <div className="flex justify-between items-center">
                        <h3 className="text-2xl font-bold font-heading">{t('dashboard.recent_runs')}</h3>
                        <a href="/runs" className="text-primary text-sm font-bold flex items-center gap-1 hover:underline">
                            View All <ArrowRight className="w-4 h-4" />
                        </a>
                    </div>

                    <div className="space-y-4">
                        {recentRuns.length > 0 ? recentRuns.map((run) => (
                            <div key={run.id} className="glass bg-card/40 p-5 rounded-2xl flex items-center justify-between group cursor-pointer hover:bg-card/60 transition-all">
                                <div className="flex items-center gap-4">
                                    <div className={`w-3 h-3 rounded-full ${run.status === 'completed' ? 'bg-emerald-500' :
                                        run.status === 'running' ? 'bg-blue-500 animate-pulse' :
                                            'bg-amber-500'
                                        }`} />
                                    <div>
                                        <h4 className="font-bold group-hover:text-primary transition-colors">Run #{run.id.slice(0, 8)}</h4>
                                        <p className="text-xs text-muted-foreground flex items-center gap-2">
                                            {run.dataset} • {run.status}
                                        </p>
                                    </div>
                                </div>
                                <div className="flex items-center gap-8">
                                    <div className="text-right">
                                        <p className="text-sm font-bold">{Math.round((run.passed_tasks / (run.total_tasks || 1)) * 100)}% Pass</p>
                                        <p className="text-xs text-muted-foreground">{run.completed_tasks}/{run.total_tasks} tasks</p>
                                    </div>
                                    <ArrowRight className="w-5 h-5 text-muted-foreground group-hover:text-primary group-hover:translate-x-1 transition-all" />
                                </div>
                            </div>
                        )) : (
                            <div className="glass bg-card/20 p-12 rounded-2xl text-center">
                                <AlertCircle className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
                                <p className="text-muted-foreground">No runs found. Start benchmarking!</p>
                            </div>
                        )}
                    </div>
                </div>

                <div className="space-y-6">
                    <h3 className="text-2xl font-bold font-heading">Benchmark Progress</h3>
                    {recentRuns.find(r => r.status === 'running') ? (
                        (() => {
                            const activeRun = recentRuns.find(r => r.status === 'running')!;
                            const progress = Math.round((activeRun.completed_tasks / (activeRun.total_tasks || 1)) * 100);
                            return (
                                <div className="glass bg-gradient-to-br from-primary/20 to-indigo-500/20 p-8 rounded-3xl border border-primary/20 relative overflow-hidden animate-pulse-subtle">
                                    <div className="relative z-10">
                                        <div className="flex justify-between items-start mb-1">
                                            <p className="text-[10px] font-black uppercase tracking-widest text-primary">Active Run</p>
                                            <div className="flex gap-1">
                                                <div className="w-1 h-1 rounded-full bg-primary animate-ping"></div>
                                                <div className="w-1 h-1 rounded-full bg-primary/40"></div>
                                            </div>
                                        </div>
                                        <h4 className="text-xl font-bold mb-6 text-wrap leading-tight">#{activeRun.id.slice(0, 8)} on {activeRun.dataset}</h4>

                                        <div className="space-y-4">
                                            <div className="flex justify-between text-xs font-bold font-mono">
                                                <span className="text-muted-foreground uppercase">Progress</span>
                                                <span className="text-primary">{progress}%</span>
                                            </div>
                                            <div className="w-full h-3 bg-background/50 rounded-full overflow-hidden p-0.5 border border-white/5">
                                                <div
                                                    className="h-full bg-primary rounded-full transition-all duration-1000 shadow-[0_0_15px_rgba(var(--primary),0.5)]"
                                                    style={{ width: `${progress}%` }}
                                                ></div>
                                            </div>

                                            <div className="grid grid-cols-2 gap-4 mt-8">
                                                <div className="bg-background/40 p-4 rounded-2xl border border-white/5">
                                                    <p className="text-[10px] text-muted-foreground font-black uppercase tracking-tighter mb-1">Resolved</p>
                                                    <p className="text-xl font-black text-primary">{activeRun.passed_tasks}</p>
                                                </div>
                                                <div className="bg-background/40 p-4 rounded-2xl border border-white/5">
                                                    <p className="text-[10px] text-muted-foreground font-black uppercase tracking-tighter mb-1">Total</p>
                                                    <p className="text-xl font-black">{activeRun.total_tasks}</p>
                                                </div>
                                            </div>
                                        </div>
                                    </div>
                                    <div className="absolute -bottom-12 -right-12 w-40 h-40 bg-primary/10 blur-3xl rounded-full"></div>
                                </div>
                            );
                        })()
                    ) : (
                        <div className="glass bg-card/20 p-8 py-12 rounded-3xl border border-border/20 text-center space-y-4">
                            <div className="w-12 h-12 bg-muted/10 rounded-2xl flex items-center justify-center mx-auto text-muted-foreground">
                                <Activity className="w-6 h-6" />
                            </div>
                            <div>
                                <p className="text-sm font-bold text-muted-foreground italic">No active runs at the moment.</p>
                                <p className="text-[10px] text-muted-foreground/50 uppercase font-bold tracking-widest mt-1">Start a benchmark to see live metrics</p>
                            </div>
                        </div>
                    )}
                </div>
            </section>
            {showRunForm && (
                <RunForm
                    onSuccess={() => {
                        setShowRunForm(false);
                        fetchData();
                    }}
                    onCancel={() => setShowRunForm(false)}
                />
            )}
        </div>
    );
};

const DashboardContent = () => (
    <RootProvider>
        <DashboardContentInner />
    </RootProvider>
);

export default DashboardContent;
