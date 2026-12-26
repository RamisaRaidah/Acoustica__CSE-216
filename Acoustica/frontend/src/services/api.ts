import { API_BASE_URL } from './config.ts';

// A sleeping Render free instance takes about a minute to answer.
const TIMEOUT_MS = 75000;
const RETRY_STATUS = [502, 503, 504];

const sleep = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

// Times out hung requests. Only GETs are retried, so nothing gets submitted twice.
async function fetchWithRetry(url: string, options: RequestInit): Promise<Response> {
    const isGet = (options.method ?? 'GET').toUpperCase() === 'GET';
    const isUpload = options.body instanceof FormData;
    const attempts = isGet ? 3 : 1;

    for (let attempt = 1; ; attempt++) {
        const signal = options.signal ?? (isUpload ? undefined : AbortSignal.timeout(TIMEOUT_MS));
        try {
            const response = await fetch(url, { ...options, signal });
            if (attempt < attempts && RETRY_STATUS.includes(response.status)) {
                await sleep(2000 * attempt);
                continue;
            }
            return response;
        } catch (error) {
            if (attempt >= attempts || options.signal?.aborted) throw error;
            await sleep(2000 * attempt);
        }
    }
}

class ApiService {
    private static _instance: ApiService;
    
    constructor() {
        
        if (ApiService._instance) {
            return ApiService._instance;
        }
        ApiService._instance = this;
    }

    getToken(): string | null {
        const user = JSON.parse(localStorage.getItem("user") || "null");
        return user?.token ?? null;
    }

    async request<T=any>(endpoint:string, options:RequestInit = {}): Promise<T> {
        try {
            const token=this.getToken();

            const headers:Record<string,string>={ ...options.headers as Record<string,string> };

            if (!(options.body instanceof FormData)) {
                headers['Content-Type'] = 'application/json';
            }

            if(token){
                headers['Authorization']=`Bearer ${token}`;
            }

            const response = await fetchWithRetry(`${API_BASE_URL}${endpoint}`,
                {
                    ...options,
                    headers,
                }
            );
            
            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                if (response.status === 401 && token && errorData.msg) {
                    localStorage.removeItem("user");
                    window.location.assign('/sign-in');
                }
                throw new Error(errorData.error || errorData.message || `HTTP error! status: ${response.status}`);
            }
            
            return await response.json();
        } 
        catch (error) {
            console.error(`API request failed for ${endpoint}:`, error);
            throw error;
        }
    }

}

export default new ApiService();