import React from 'react';
import { useLanguage } from '../context/LanguageContext';
import { useTheme } from '../context/ThemeContext';
import { LayoutDashboard, Database, Cpu, Activity, Globe, Sun, Moon, Settings } from 'lucide-react';
import { RootProvider } from '../context/RootProvider';

const NavbarInner = () => {
    const { t, locale, setLocale } = useLanguage();
    const { theme, toggleTheme } = useTheme();

    const navItems = [
        { name: t('nav.dashboard'), href: '/', icon: LayoutDashboard },
        { name: t('nav.models'), href: '/models', icon: Database },
        { name: t('nav.agents'), href: '/agents', icon: Cpu },
        { name: t('nav.runs'), href: '/runs', icon: Activity },
        { name: t('nav.leaderboard'), href: '/leaderboard', icon: Globe },
        { name: t('nav.settings'), href: '/settings', icon: Settings },
    ];

    return (
        <header className="fixed top-4 left-1/2 -translate-x-1/2 w-[95%] max-w-7xl z-50 glass rounded-2xl overflow-hidden">
            <div className="max-w-7xl mx-auto px-6 h-20 flex justify-between items-center">
                <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-primary rounded-xl flex items-center justify-center shadow-lg shadow-primary/20">
                        <Activity className="text-primary-foreground w-6 h-6" />
                    </div>
                    <span className="text-xl font-bold tracking-tight font-heading">
                        Agent<span className="text-primary">Bench</span>
                    </span>
                </div>

                <nav className="hidden md:flex items-center gap-8">
                    {navItems.map((item) => (
                        <a
                            key={item.href}
                            href={item.href}
                            className="flex items-center gap-2 text-sm font-medium text-muted-foreground hover:text-foreground transition-colors"
                        >
                            <item.icon className="w-4 h-4" />
                            {item.name}
                        </a>
                    ))}
                </nav>

                <div className="flex items-center gap-4">
                    <button
                        onClick={() => setLocale(locale === 'en' ? 'pt' : 'en')}
                        className="w-10 h-10 rounded-full flex items-center justify-center border border-border bg-card hover:bg-accent transition-colors text-xs font-bold uppercase"
                    >
                        {locale}
                    </button>

                    <button
                        onClick={toggleTheme}
                        className="w-10 h-10 rounded-full flex items-center justify-center border border-border bg-card hover:bg-accent transition-colors"
                    >
                        {theme === 'light' ? <Moon className="w-4 h-4" /> : <Sun className="w-4 h-4" />}
                    </button>

                    <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-primary to-blue-600 shadow-md"></div>
                </div>
            </div>
        </header>
    );
};

const Navbar = () => (
    <RootProvider>
        <NavbarInner />
    </RootProvider>
);

export default Navbar;
