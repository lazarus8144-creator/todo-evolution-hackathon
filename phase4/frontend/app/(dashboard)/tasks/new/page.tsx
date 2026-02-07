// T044 - New task page (Server Component rendering TaskForm in create mode)

import TaskForm from '@/components/features/tasks/TaskForm';

export default function NewTaskPage() {
  return (
    <section className="max-w-xl">
      <h1 className="text-3xl font-bold mb-6">Create New Task</h1>
      <TaskForm mode="create" />
    </section>
  );
}
