// Task types
export type PriorityLevel = 'low' | 'medium' | 'high' | 'urgent';

export interface Tag {
  id: string;
  name: string;
  color: string | null;
  created_at: string;
}

export interface Category {
  id: string;
  name: string;
  description: string | null;
  color: string | null;
  created_at: string;
}

export interface RecurrenceRule {
  id: string;
  frequency: 'daily' | 'weekly' | 'monthly' | 'yearly' | 'custom';
  interval: number;
  days_of_week: string | null;
  day_of_month: number | null;
  month_of_year: number | null;
  end_date: string | null;
  max_occurrences: number | null;
}

export interface Reminder {
  id: string;
  remind_at: string;
  is_sent: boolean;
  sent_at: string | null;
  notification_type: string;
}

export interface Task {
  id: string;
  title: string;
  description: string | null;
  completed: boolean;
  due_date: string | null;
  priority: PriorityLevel;
  estimated_duration: number | null;
  category: Category | null;
  tags: Tag[];
  reminders: Reminder[];
  recurrence_rule: RecurrenceRule | null;
  parent_task_id: string | null;
  created_at: string;
  updated_at: string;
  completed_at: string | null;
}

export interface TaskListResponse {
  items: Task[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface TaskCreate {
  title: string;
  description?: string;
  due_date?: string;
  priority?: PriorityLevel;
  estimated_duration?: number;
  category_id?: string;
  tag_ids?: string[];
  parent_task_id?: string;
}

export interface TaskUpdate {
  title?: string;
  description?: string;
  completed?: boolean;
  due_date?: string;
  priority?: PriorityLevel;
  estimated_duration?: number;
  category_id?: string;
  tag_ids?: string[];
}

// User types
export interface User {
  id: string;
  email: string;
  full_name: string | null;
  is_active: boolean;
  created_at: string;
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData {
  email: string;
  password: string;
  full_name?: string;
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

// Chat types
export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  actions_taken?: string[];
  timestamp: Date;
}

export interface ChatResponse {
  message: string;
  actions_taken: string[];
}

// API types
export interface ApiError {
  detail: string;
}

export interface TaskFilter {
  search?: string;
  completed?: boolean;
  priority?: PriorityLevel[];
  category_id?: string;
  tag_ids?: string[];
  due_date_from?: string;
  due_date_to?: string;
  sort_by?: string;
  sort_order?: 'asc' | 'desc';
  page?: number;
  page_size?: number;
}
