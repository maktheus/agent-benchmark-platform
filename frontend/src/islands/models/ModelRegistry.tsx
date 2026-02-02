import React, { useEffect, useState } from 'react';
import { useLanguage } from '../../context/LanguageContext';
import ModelCard from '../../components/models/ModelCard';
import ModelForm from './ModelForm';
import { api } from '../../lib/api';
import type { Model } from '../../types/api';
import { Plus, Search, Filter, Database, RefreshCw } from 'lucide-react';
import { RootProvider } from '../../context/RootProvider';

const ModelRegistryInner = () => {
    const { t } = useLanguage();
    const [models, setModels] = useState<Model[]>([]);
    const [loading, setLoading] = useState(true);
    const [search, setSearch] = useState('');
    const [showForm, setShowForm] = useState(false);

    const fetchModels = async () => {
        setLoading(true);
        try {
            const data = await api.getModels();
            setModels(data);
        } catch (error) {
            console.error("Failed to fetch models", error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchModels();
    }, []);

    const filteredModels = models.filter(m =>
        m.name.toLowerCase().includes(search.toLowerCase()) ||
        m.provider.toLowerCase().includes(search.toLowerCase())
    );

    return (
        <div className="space-y-8 animate-fade-in">
            <header className="flex flex-col md:flex-row justify-between items-start md:items-end gap-6">
                <div>
                    <h1 className="text-4xl font-bold font-heading mb-2 tracking-tight">Model Registry</h1>
                    <p className="text-muted-foreground italic">Manage LLM configurations and provider credentials.</p>
                </div>
                <button
                    onClick={() => setShowForm(true)}
                    className="bg-primary text-primary-foreground px-6 py-3 rounded-xl font-bold shadow-lg shadow-primary/20 hover:scale-105 transition-transform flex items-center gap-2"
                >
                    <Plus className="w-5 h-5" />
                    Add New Model
                </button>
            </header>

            <div className="flex flex-col md:flex-row gap-4 items-center justify-between">
                <div className="relative w-full md:max-w-md group">
                    <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground group-focus-within:text-primary transition-colors" />
                    <input
                        type="text"
                        placeholder="Search models..."
                        value={search}
                        onChange={(e) => setSearch(e.target.value)}
                        className="w-full pl-12 pr-4 py-3 bg-card/40 border border-border/40 rounded-2xl focus:ring-2 focus:ring-primary/20 focus:border-primary outline-none transition-all placeholder:text-muted-foreground/50"
                    />
                </div>
                <div className="flex items-center gap-2">
                    <button className="p-3 bg-card/40 border border-border/40 rounded-xl hover:bg-card/60 transition-colors text-muted-foreground">
                        <Filter className="w-5 h-5" />
                    </button>
                    <button
                        onClick={fetchModels}
                        className="p-3 bg-card/40 border border-border/40 rounded-xl hover:bg-card/60 transition-colors text-muted-foreground"
                    >
                        <RefreshCw className={`w-5 h-5 ${loading ? 'animate-spin' : ''}`} />
                    </button>
                </div>
            </div>

            {loading ? (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {[1, 2, 3].map(i => (
                        <div key={i} className="glass bg-card/20 h-[300px] rounded-2xl animate-pulse" />
                    ))}
                </div>
            ) : filteredModels.length > 0 ? (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {filteredModels.map(model => (
                        <ModelCard key={model.id} model={model} />
                    ))}
                </div>
            ) : (
                <div className="glass bg-card/20 p-20 rounded-3xl text-center space-y-4">
                    <div className="w-16 h-16 bg-muted/20 rounded-2xl flex items-center justify-center mx-auto text-muted-foreground">
                        <Database className="w-8 h-8" />
                    </div>
                    <div>
                        <h3 className="text-xl font-bold">No models found</h3>
                        <p className="text-muted-foreground">Register your first LLM provider to get started.</p>
                    </div>
                    <button
                        onClick={() => setShowForm(true)}
                        className="bg-secondary text-secondary-foreground px-6 py-2 rounded-xl font-bold hover:bg-secondary/80 transition-colors mt-4"
                    >
                        Connect Model
                    </button>
                </div>
            )}

            {showForm && (
                <ModelForm
                    onSuccess={() => {
                        setShowForm(false);
                        fetchModels();
                    }}
                    onCancel={() => setShowForm(false)}
                />
            )}
        </div>
    );
};

const ModelRegistry = () => (
    <RootProvider>
        <ModelRegistryInner />
    </RootProvider>
);

export default ModelRegistry;
