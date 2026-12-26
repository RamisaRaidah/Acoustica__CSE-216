import { useEffect, useState } from 'react';
import { API_BASE_URL } from '@/services/config';

type Status = 'ok' | 'waking' | 'down';

// Pings /health as soon as the site opens, so a sleeping backend starts waking
// right away, and tells the visitor why things are slow.
export default function ServerStatus() {
    const [status, setStatus] = useState<Status>('ok');

    useEffect(() => {
        let stopped = false;
        let checking = false;

        async function check() {
            if (checking || document.hidden) return;
            checking = true;
            const started = Date.now();
            const slow = setTimeout(() => !stopped && setStatus('waking'), 3000);

            while (!stopped) {
                try {
                    const res = await fetch(`${API_BASE_URL.replace(/\/$/, '')}/health`, {
                        signal: AbortSignal.timeout(75000),
                    });
                    if (res.ok) {
                        if (!stopped) setStatus('ok');
                        break;
                    }
                } catch {
                    // still starting; try again below
                }
                if (Date.now() - started > 180000) {
                    if (!stopped) setStatus('down');
                    break;
                }
                await new Promise(resolve => setTimeout(resolve, 3000));
            }

            clearTimeout(slow);
            checking = false;
        }

        check();
        document.addEventListener('visibilitychange', check);
        return () => {
            stopped = true;
            document.removeEventListener('visibilitychange', check);
        };
    }, []);

    if (status === 'ok') return null;

    return (
        <div role="status" style={{
            position: 'fixed', bottom: 16, left: '50%', transform: 'translateX(-50%)',
            zIndex: 10000, padding: '10px 16px', borderRadius: 8, maxWidth: '90vw',
            background: '#222', color: '#fff', fontSize: 14, textAlign: 'center',
        }}>
            {status === 'waking'
                ? 'Waking up the server. This can take about a minute.'
                : <>The server is not responding. <button onClick={() => window.location.reload()}
                    style={{ color: '#fff', textDecoration: 'underline', cursor: 'pointer' }}>Reload</button></>}
        </div>
    );
}
