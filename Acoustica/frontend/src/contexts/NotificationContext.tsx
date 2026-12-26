import api from '@/services/api';
import { createContext, useContext, useEffect, useState } from 'react';
import { useAuth } from './AuthContext';

export interface Notification {
    notification_id: number;
    text: string;
    date_time: string;
    is_read: boolean;
}

interface NotificationContextType {
    notifications: Notification[];
    unreadCount: number;
    markAllRead: () => Promise<void>;
}

const NotificationContext = createContext<NotificationContextType | null>(null);

export function NotificationProvider({ children }: { children: React.ReactNode }) {
    const { user } = useAuth();
    const [notifications, setNotifications] = useState<Notification[]>([]);
    const [unreadCount, setUnreadCount] = useState(0);

    // Short polling instead of a live stream: each stream held a backend thread forever.
    useEffect(() => {
        if (!user?.token) return;
        let stopped = false;

        async function load() {
            if (document.hidden) return;
            try {
                const data = await api.request('/api/notifications');
                if (stopped) return;
                setNotifications(data.notifications);
                setUnreadCount(data.unread_count);
            } catch {
                // api.request already logs it; the next poll tries again
            }
        }

        load();
        const interval = setInterval(load, 30000);
        document.addEventListener('visibilitychange', load);

        return () => {
            stopped = true;
            clearInterval(interval);
            document.removeEventListener('visibilitychange', load);
        };
    }, [user?.token]);

    const markAllRead = async () => {
        if (!user?.token) return;
        try {
            await api.request('/api/notifications/mark-read', { method: 'POST' });
            setUnreadCount(0);
            setNotifications(prev =>
                prev.map(n => ({ ...n, is_read: true }))
            );
        } catch (err) {
            console.error('Failed to mark notifications as read:', err);
        }
    };

    return (
        <NotificationContext.Provider value={{ notifications, unreadCount, markAllRead }}>
            {children}
        </NotificationContext.Provider>
    );
}

export function useNotifications() {
    const ctx = useContext(NotificationContext);
    if (!ctx) throw new Error('useNotifications must be used inside NotificationProvider');
    return ctx;
}