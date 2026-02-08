"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Plus } from "lucide-react";
import { TaskCard } from "@/components/task-card";
import { toast } from "sonner";
import { apiClient } from "@/lib/api";

type TaskFilter = "all" | "active" | "completed";

interface Task {
  id: number | string;
  title: string;
  description?: string;
  completed: boolean;
  createdAt: string;
  updatedAt: string;
}

export default function TasksPage() {
  const router = useRouter();
  const [tasks, setTasks] = useState<Task[]>([]);
  const [filter, setFilter] = useState<TaskFilter>("all");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    try {
      setIsLoading(true);
      // TODO: Replace with actual API call
      // const data = await apiClient.get<Task[]>("/tasks");

      // Simulate API call with dummy data
      await new Promise((resolve) => setTimeout(resolve, 500));
      const dummyTasks: Task[] = [
        {
          id: 1,
          title: "Complete project documentation",
          description: "Write comprehensive documentation for the new feature",
          completed: false,
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString(),
        },
        {
          id: 2,
          title: "Review pull requests",
          description: "Review and merge pending pull requests",
          completed: true,
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString(),
        },
      ];
      setTasks(dummyTasks);
    } catch (error: any) {
      toast.error("Failed to load tasks");
      console.error(error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleToggle = async (id: number | string) => {
    // Optimistic update
    setTasks((prev) =>
      prev.map((task) =>
        task.id === id ? { ...task, completed: !task.completed } : task
      )
    );

    try {
      // TODO: Replace with actual API call
      // await apiClient.patch(`/tasks/${id}`, { completed: !task.completed });
      await new Promise((resolve) => setTimeout(resolve, 300));
      toast.success("Task updated");
    } catch (error: any) {
      // Rollback on error
      setTasks((prev) =>
        prev.map((task) =>
          task.id === id ? { ...task, completed: !task.completed } : task
        )
      );
      toast.error("Failed to update task");
    }
  };

  const handleDelete = async (id: number | string) => {
    if (!confirm("Are you sure you want to delete this task?")) {
      return;
    }

    // Optimistic update
    setTasks((prev) => prev.filter((task) => task.id !== id));

    try {
      // TODO: Replace with actual API call
      // await apiClient.delete(`/tasks/${id}`);
      await new Promise((resolve) => setTimeout(resolve, 300));
      toast.success("Task deleted");
    } catch (error: any) {
      // Rollback on error
      fetchTasks();
      toast.error("Failed to delete task");
    }
  };

  const handleEdit = (id: number | string) => {
    router.push(`/tasks/${id}`);
  };

  const filteredTasks = tasks.filter((task) => {
    if (filter === "active") return !task.completed;
    if (filter === "completed") return task.completed;
    return true;
  });

  const isEmpty = filteredTasks.length === 0;

  return (
    <div className="max-w-4xl mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-foreground mb-2">My Tasks</h1>
          <p className="text-muted-foreground">
            {tasks.length} {tasks.length === 1 ? "task" : "tasks"} total
          </p>
        </div>
        <button
          onClick={() => router.push("/tasks/new")}
          className="flex items-center space-x-2 px-4 py-2 bg-primary text-primary-foreground rounded-md hover:bg-primary/90 transition-colors"
        >
          <Plus className="h-5 w-5" />
          <span>New Task</span>
        </button>
      </div>

      {/* Filter Tabs */}
      <div className="flex space-x-1 mb-6 border-b border-border">
        {(["all", "active", "completed"] as TaskFilter[]).map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`px-4 py-2 text-sm font-medium capitalize transition-colors relative ${
              filter === f
                ? "text-primary"
                : "text-muted-foreground hover:text-foreground"
            }`}
          >
            {f}
            {filter === f && (
              <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-primary" />
            )}
          </button>
        ))}
      </div>

      {/* Loading State */}
      {isLoading && (
        <div className="space-y-4">
          {[1, 2, 3].map((i) => (
            <div
              key={i}
              className="bg-card border border-border rounded-lg p-4 animate-pulse"
            >
              <div className="flex items-start space-x-3">
                <div className="w-5 h-5 bg-muted rounded-full" />
                <div className="flex-1 space-y-2">
                  <div className="h-4 bg-muted rounded w-3/4" />
                  <div className="h-3 bg-muted rounded w-1/2" />
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Empty State */}
      {!isLoading && isEmpty && (
        <div className="text-center py-12">
          <div className="w-16 h-16 bg-muted rounded-full flex items-center justify-center mx-auto mb-4">
            <Plus className="h-8 w-8 text-muted-foreground" />
          </div>
          <h3 className="text-lg font-medium text-foreground mb-2">
            No tasks found
          </h3>
          <p className="text-muted-foreground mb-6">
            {filter === "all"
              ? "Get started by creating your first task"
              : `No ${filter} tasks`}
          </p>
          {filter === "all" && (
            <button
              onClick={() => router.push("/tasks/new")}
              className="px-4 py-2 bg-primary text-primary-foreground rounded-md hover:bg-primary/90 transition-colors"
            >
              Create Task
            </button>
          )}
        </div>
      )}

      {/* Task List */}
      {!isLoading && !isEmpty && (
        <div className="space-y-3">
          {filteredTasks.map((task) => (
            <TaskCard
              key={task.id}
              task={task}
              onToggle={handleToggle}
              onDelete={handleDelete}
              onEdit={handleEdit}
            />
          ))}
        </div>
      )}
    </div>
  );
}