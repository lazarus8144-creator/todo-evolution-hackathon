import type {
  Task,
  TaskCreate,
  TaskUpdate,
  TaskListResponse,
  TaskFilter,
  User,
  AuthTokens,
  LoginCredentials,
  RegisterData,
  Tag,
  Category,
  ChatResponse,
} from '@/types';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

class ApiClient {
  private accessToken: string | null = null;

  setAccessToken(token: string | null) {
    this.accessToken = token;
  }

  private async fetch<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    if (this.accessToken) {
      headers['Authorization'] = `Bearer ${this.accessToken}`;
    }

    const response = await fetch(`${API_URL}${endpoint}`, {
      ...options,
      headers,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(error.detail || `HTTP ${response.status}`);
    }

    if (response.status === 204) {
      return undefined as T;
    }

    return response.json();
  }

  // Auth endpoints
  async login(credentials: LoginCredentials): Promise<AuthTokens> {
    const formData = new URLSearchParams();
    formData.append('username', credentials.email);
    formData.append('password', credentials.password);

    const response = await fetch(`${API_URL}/api/v1/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Login failed' }));
      throw new Error(error.detail);
    }

    return response.json();
  }

  async register(data: RegisterData): Promise<User> {
    return this.fetch<User>('/api/v1/auth/register', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getCurrentUser(): Promise<User> {
    return this.fetch<User>('/api/v1/auth/me');
  }

  async refreshToken(refreshToken: string): Promise<AuthTokens> {
    return this.fetch<AuthTokens>('/api/v1/auth/refresh', {
      method: 'POST',
      body: JSON.stringify({ refresh_token: refreshToken }),
    });
  }

  // Task endpoints
  async getTasks(filter?: TaskFilter): Promise<TaskListResponse> {
    const params = new URLSearchParams();
    if (filter) {
      Object.entries(filter).forEach(([key, value]) => {
        if (value !== undefined && value !== null) {
          if (Array.isArray(value)) {
            value.forEach((v) => params.append(key, String(v)));
          } else {
            params.append(key, String(value));
          }
        }
      });
    }
    const query = params.toString();
    return this.fetch<TaskListResponse>(`/api/v1/tasks${query ? `?${query}` : ''}`);
  }

  async getTask(id: string): Promise<Task> {
    return this.fetch<Task>(`/api/v1/tasks/${id}`);
  }

  async createTask(data: TaskCreate): Promise<Task> {
    return this.fetch<Task>('/api/v1/tasks', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async updateTask(id: string, data: TaskUpdate): Promise<Task> {
    return this.fetch<Task>(`/api/v1/tasks/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    });
  }

  async deleteTask(id: string): Promise<void> {
    return this.fetch<void>(`/api/v1/tasks/${id}`, {
      method: 'DELETE',
    });
  }

  async completeTask(id: string): Promise<Task> {
    return this.fetch<Task>(`/api/v1/tasks/${id}/complete`, {
      method: 'POST',
    });
  }

  async uncompleteTask(id: string): Promise<Task> {
    return this.fetch<Task>(`/api/v1/tasks/${id}/uncomplete`, {
      method: 'POST',
    });
  }

  // Tag endpoints
  async getTags(): Promise<Tag[]> {
    return this.fetch<Tag[]>('/api/v1/tags');
  }

  async createTag(data: { name: string; color?: string }): Promise<Tag> {
    return this.fetch<Tag>('/api/v1/tags', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async deleteTag(id: string): Promise<void> {
    return this.fetch<void>(`/api/v1/tags/${id}`, {
      method: 'DELETE',
    });
  }

  // Category endpoints
  async getCategories(): Promise<Category[]> {
    return this.fetch<Category[]>('/api/v1/categories');
  }

  async createCategory(data: { name: string; description?: string; color?: string }): Promise<Category> {
    return this.fetch<Category>('/api/v1/categories', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async deleteCategory(id: string): Promise<void> {
    return this.fetch<void>(`/api/v1/categories/${id}`, {
      method: 'DELETE',
    });
  }

  // Chat endpoints
  async sendChatMessage(content: string): Promise<ChatResponse> {
    return this.fetch<ChatResponse>('/api/v1/chat', {
      method: 'POST',
      body: JSON.stringify({ content }),
    });
  }
}

export const apiClient = new ApiClient();
