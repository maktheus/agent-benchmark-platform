import React, { useState, useEffect } from 'react';
import { useLanguage } from '../../context/LanguageContext';
import { api } from '../../lib/api';
import type { Agent } from '../../types/api';
import { X, Play, Cpu, Database, Loader2, Info } from 'lucide-react';

interface RunFormProps {
    onSuccess: () => void;
    onCancel: () => void;
}

const RunForm: React.FC<RunFormProps> = ({ onSuccess, onCancel }) => {
    const { t } = useLanguage();
    const [loading, setLoading] = useState(false);
    const [agents, setAgents] = useState<Agent[]>([]);
    const [loadingAgents, setLoadingAgents] = useState(true);

    const [formData, setFormData] = useState({
        agent_id: '',
        dataset: 'swe-bench-lite',
        dataset_version: 'v1',
        task_ids: [] as string[],
        metadata: {}
    });

    useEffect(() => {
        const fetchAgents = async () => {
            try {
                const data = await api.getAgents();
                setAgents(data);
                if (data.length > 0) {
                    setFormData(prev => ({ ...prev, agent_id: data[0].id }));
                }
            } catch (error) {
                console.error("Failed to fetch agents", error);
            } finally {
                setLoadingAgents(false);
            }
        };
        fetchAgents();
    }, []);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!formData.agent_id) return;

        setLoading(true);
        try {
            await api.createRun(formData);
            onSuccess();
        } catch (error: any) {
            console.error("Failed to create run", error);
            alert(error.message || "Failed to launch run");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-6 bg-background/80 backdrop-blur-sm animate-fade-in">
            <div className="glass bg-card/90 rounded-3xl w-full max-w-xl border border-border/40 shadow-2xl overflow-hidden">
                <div className="flex justify-between items-center p-6 border-b border-border/40">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 bg-emerald-500/10 rounded-xl flex items-center justify-center text-emerald-500">
                            <Play className="w-6 h-6 fill-current" />
                        </div>
                        <h3 className="text-xl font-bold font-heading">Launch Benchmark</h3>
                    </div>
                    <button onClick={onCancel} className="text-muted-foreground hover:text-foreground p-2 rounded-full hover:bg-muted/20 transition-all">
                        <X className="w-6 h-6" />
                    </button>
                </div>

                <form onSubmit={handleSubmit} className="p-8 space-y-6">
                    <div className="space-y-2">
                        <label className="text-sm font-bold uppercase tracking-widest text-muted-foreground">Select Agent</label>
                        <div className="relative">
                            <Cpu className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                            <select
                                value={formData.agent_id}
                                onChange={e => setFormData({ ...formData, agent_id: e.target.value })}
                                disabled={loadingAgents}
                                className="w-full bg-background/40 border border-border/40 rounded-xl pl-12 pr-4 py-3 outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary transition-all appearance-none"
                            >
                                {agents.map(a => (
                                    <option key={a.id} value={a.id}>{a.name} (v{a.version})</option>
                                ))}
                                {agents.length === 0 && <option value="">No agents found</option>}
                            </select>
                        </div>
                    </div>

                    <div className="space-y-2">
                        <label className="text-sm font-bold uppercase tracking-widest text-muted-foreground">Dataset</label>
                        <div className="relative">
                            <Database className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                            <select
                                value={formData.dataset}
                                onChange={e => setFormData({ ...formData, dataset: e.target.value })}
                                className="w-full bg-background/40 border border-border/40 rounded-xl pl-12 pr-4 py-3 outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary transition-all appearance-none"
                            >
                                <option value="swe-bench-lite">SWE-bench Lite</option>
                                <option value="swe-bench-verified">SWE-bench Verified</option>
                                <option value="swe-bench-full">SWE-bench Full</option>
                            </select>
                        </div>
                    </div>

                    <div className="p-4 bg-indigo-500/5 border border-indigo-500/10 rounded-2xl flex items-start gap-4">
                        <Info className="w-5 h-5 text-indigo-500 shrink-0 mt-0.5" />
                        <div className="text-xs text-muted-foreground leading-relaxed">
                            <p className="font-bold text-indigo-500 mb-1 uppercase tracking-wider">Resource Tip</p>
                            Launching a full SWE-bench run can take several hours and consume significant API credits. We recommend starting with <strong>Lite</strong> for rapid testing.
                        </div>
                    </div>
                </form>

                <div className="p-6 border-t border-border/40 bg-background/50 flex gap-4">
                    <button
                        onClick={handleSubmit}
                        disabled={loading || !formData.agent_id}
                        className="flex-1 bg-primary text-primary-foreground px-6 py-4 rounded-xl font-bold shadow-lg shadow-primary/20 hover:scale-[1.02] transition-all flex items-center justify-center gap-3 disabled:opacity-50"
                    >
                        {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Play className="w-5 h-5 fill-current" />}
                        Initialize Benchmark Run
                    </button>
                </div>
            </div>
        </div>
    );
};

export default RunForm;
