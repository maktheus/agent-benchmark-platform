import React, { useEffect, useState } from 'react';
import { useLanguage } from '../../context/LanguageContext';
import { api } from '../../lib/api';
import { Trophy, Medal, Star, TrendingUp, DollarSign, Cpu } from 'lucide-react';

interface LeaderboardEntry {
    rank: number;
    agent_name: string;
    model_name: string;
    pass_rate: number;
    avg_cost: number;
    total_runs: number;
}

const LeaderboardTable = () => {
    const { t } = useLanguage();
    const [entries, setEntries] = useState<LeaderboardEntry[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchLeaderboard = async () => {
            setLoading(true);
            try {
                const [runs, agents, models] = await Promise.all([
                    api.getRuns(),
                    api.getAgents(),
                    api.getModels()
                ]);

                // Aggregate metrics per agent
                const agentStats = runs.reduce((acc: any, run) => {
                    if (!acc[run.agent_id]) {
                        acc[run.agent_id] = {
                            agent_id: run.agent_id,
                            total_passed: 0,
                            total_tasks: 0,
                            total_cost: 0,
                            total_runs: 0
                        };
                    }
                    acc[run.agent_id].total_passed += run.passed_tasks;
                    acc[run.agent_id].total_tasks += run.total_tasks;
                    acc[run.agent_id].total_cost += run.total_cost;
                    acc[run.agent_id].total_runs += 1;
                    return acc;
                }, {});

                const leaderboardEntries: LeaderboardEntry[] = Object.values(agentStats)
                    .map((stat: any) => {
                        const agent = agents.find(a => a.id === stat.agent_id);
                        const model = models.find(m => m.id === agent?.model_id);
                        return {
                            rank: 0, // Will set after sorting
                            agent_name: agent?.name || 'Unknown Agent',
                            model_name: model?.name || 'Unknown Model',
                            pass_rate: Math.round((stat.total_passed / (stat.total_tasks || 1)) * 1000) / 10,
                            avg_cost: stat.total_cost / (stat.total_runs || 1),
                            total_runs: stat.total_runs
                        };
                    })
                    .sort((a, b) => b.pass_rate - a.pass_rate)
                    .map((entry, idx) => ({ ...entry, rank: idx + 1 }));

                setEntries(leaderboardEntries);
            } catch (error) {
                console.error("Failed to fetch leaderboard", error);
            } finally {
                setLoading(false);
            }
        };
        fetchLeaderboard();
    }, []);

    return (
        <div className="glass bg-card/40 rounded-3xl border border-border/40 overflow-hidden shadow-2xl animate-fade-in">
            <div className="p-8 border-b border-border/40 bg-background/20 flex justify-between items-center">
                <div className="flex items-center gap-3">
                    <Trophy className="w-8 h-8 text-amber-500" />
                    <h3 className="text-2xl font-bold font-heading">Global Rankings</h3>
                </div>
                <div className="flex gap-2">
                    <select className="bg-background/40 border border-border/40 rounded-xl px-4 py-2 text-xs font-bold font-sans outline-none">
                        <option>SWE-bench Lite</option>
                        <option>HumanEval</option>
                        <option>MBPP</option>
                    </select>
                </div>
            </div>

            <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                    <thead>
                        <tr className="bg-background/20 text-[10px] font-bold uppercase tracking-[0.2em] text-muted-foreground">
                            <th className="px-8 py-4">Rank</th>
                            <th className="px-8 py-4">Agent & Model</th>
                            <th className="px-8 py-4 text-center">Pass Rate</th>
                            <th className="px-8 py-4 text-center">Avg Cost</th>
                            <th className="px-8 py-4 text-center">Efficiency</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-border/20">
                        {entries.map((entry) => (
                            <tr key={entry.rank} className="group hover:bg-primary/5 transition-colors cursor-pointer">
                                <td className="px-8 py-6">
                                    <div className="flex items-center gap-3">
                                        {entry.rank === 1 ? <Medal className="w-6 h-6 text-amber-500" /> :
                                            entry.rank === 2 ? <Medal className="w-6 h-6 text-slate-400" /> :
                                                entry.rank === 3 ? <Medal className="w-6 h-6 text-amber-700" /> :
                                                    <span className="w-6 text-center font-bold text-muted-foreground">{entry.rank}</span>}
                                    </div>
                                </td>
                                <td className="px-8 py-6">
                                    <div className="flex items-center gap-4">
                                        <div className="w-10 h-10 bg-card rounded-xl border border-border/40 flex items-center justify-center text-primary group-hover:bg-primary group-hover:text-white transition-all">
                                            <Cpu className="w-5 h-5" />
                                        </div>
                                        <div>
                                            <p className="font-bold group-hover:text-primary transition-colors text-lg">{entry.agent_name}</p>
                                            <p className="text-xs text-muted-foreground font-medium">{entry.model_name}</p>
                                        </div>
                                    </div>
                                </td>
                                <td className="px-8 py-6 text-center">
                                    <div className="inline-flex items-center gap-2 bg-emerald-500/10 text-emerald-500 px-3 py-1 rounded-full font-bold">
                                        <TrendingUp className="w-4 h-4" />
                                        {entry.pass_rate}%
                                    </div>
                                </td>
                                <td className="px-8 py-6 text-center font-mono font-bold">
                                    ${entry.avg_cost.toFixed(2)}
                                </td>
                                <td className="px-8 py-6 text-center">
                                    <div className="flex items-center justify-center gap-1">
                                        {[1, 2, 3, 4, 5].map(star => (
                                            <Star
                                                key={star}
                                                className={`w-3.5 h-3.5 ${star <= (6 - entry.rank) ? 'fill-amber-500 text-amber-500' : 'text-muted/20'}`}
                                            />
                                        ))}
                                    </div>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            <div className="p-6 bg-background/20 border-t border-border/40 text-center text-xs text-muted-foreground italic">
                * Aggregated results from over {entries.reduce((acc, e) => acc + e.total_runs, 0)} total benchmark runs.
            </div>
        </div>
    );
};

export default LeaderboardTable;
