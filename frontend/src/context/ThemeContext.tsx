import React, { createContext, useContext, useEffect, useState } from 'react';

type ThemeMode = 'light' | 'dark' | 'custom';

interface ThemeContextType {
    theme: ThemeMode;
    setTheme: (theme: ThemeMode) => void;
    customTheme: Record<string, string> | null;
    setCustomTheme: (json: Record<string, string>) => void;
    toggleTheme: () => void;
}

const ThemeContext = createContext<ThemeContextType | undefined>(undefined);

export const ThemeProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
    const [theme, setThemeState] = useState<ThemeMode>('dark');
    const [customTheme, setCustomThemeState] = useState<Record<string, string> | null>(null);

    useEffect(() => {
        // Load saved preference
        const savedTheme = localStorage.getItem('theme') as ThemeMode;
        const savedCustom = localStorage.getItem('custom-theme');

        if (savedTheme) setThemeState(savedTheme);
        if (savedCustom) setCustomThemeState(JSON.parse(savedCustom));
    }, []);

    useEffect(() => {
        const root = window.document.documentElement;
        root.classList.remove('light', 'dark');

        if (theme === 'custom' && customTheme) {
            // Apply custom variables
            Object.entries(customTheme).forEach(([key, value]) => {
                root.style.setProperty(`--${key}`, value);
            });
        } else {
            // Clear custom styles
            root.removeAttribute('style');
            root.classList.add(theme);
        }

        localStorage.setItem('theme', theme);
    }, [theme, customTheme]);

    const setTheme = (t: ThemeMode) => setThemeState(t);

    const setCustomTheme = (json: Record<string, string>) => {
        setCustomThemeState(json);
        localStorage.setItem('custom-theme', JSON.stringify(json));
        setThemeState('custom');
    };

    const toggleTheme = () => {
        setThemeState(prev => prev === 'light' ? 'dark' : 'light');
    };

    return (
        <ThemeContext.Provider value={{ theme, setTheme, customTheme, setCustomTheme, toggleTheme }}>
            {children}
        </ThemeContext.Provider>
    );
};

export const useTheme = () => {
    const context = useContext(ThemeContext);
    if (context === undefined) {
        throw new Error('useTheme must be used within a ThemeProvider');
    }
    return context;
};
