"use client";

import { useRouter, useParams } from "next/navigation";
import { TaskForm, TaskFormData } from "@/components/task-form";
import { toast } from "sonner";
import { apiClient } from "@/lib/api";
import { ArrowLeft } from "lucide-react";
import { useEffect, useState } from "react";

interface Task {
  id: number | string;
  title: string;
  description?: string;
  completed: boolean;
  createdAt: string;
  updatedAt: string;
}

export default function TaskDetailPage() {
  const router = useRouter();
  const params = useParams();
  const taskId = params.id;

  const [task, setTask] = useState<Task | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchTask();
  }, [taskId]);

  const fetchTask = async () => {
    try {
      setIsLoading(true);
      // TODO: Replace with actual API call
      // const data = await apiClient.get<Task>(`/tasks/${taskId}`);

      // Simulate API call with dummy data
      await new Promise((resolve) => setTimeout(resolve, 500));
      const dummyTask: Task = {
        id: taskId as string,
        title: "Sample Task",
        description: "This is a sample task description",
        completed: false,
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      };
      setTask(dummyTask);
    } catch (error: any) {
      setError(error.message || "Failed to load task");
      toast.error("Failed to load task");
    } finally {
      setIsLoading(false);
    }
  };

  const handleSubmit = async (data: TaskFormData) => {
    try {
      // TODO: Replace with actual API call
      // await apiClient.put(`/tasks/${taskId}`, data);

      // Simulate API call
      await new Promise((resolve) => setTimeout(resolve, 500));

      toast.success("Task updated successfully!");
      router.push("/tasks");
    } catch (error: any) {
      toast.error(error.message || "Failed to update task");
      throw error;
    }
  };

  const handleCancel = () => {
    router.push("/tasks");
  };

  if (isLoading) {
    return (
      <div className="max-w-2xl mx-auto">
        <div className="animate-pulse">
          <div className="h-8 bg-muted rounded w-1/4 mb-4" />
          <div className="h-10 bg-muted rounded w-1/2 mb-2" />
          <div className="h-6 bg-muted rounded w-1/3 mb-8" />
          <div className="bg-card border border-border rounded-lg p-6">
            <div className="space-y-6">
              <div className="h-20 bg-muted rounded" />
              <div className="h-32 bg-muted rounded" />
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (error || !task) {
    return (
      <div className="max-w-2xl mx-auto">
        <div className="text-center py-12">
          <h2 className="text-2xl font-bold text-foreground mb-2">
            Task not found
          </h2>
          <p className="text-muted-foreground mb-6">
            The task you're looking for doesn't exist or has been deleted.
          </p>
          <button
            onClick={() => router.push("/tasks")}
            className="px-4 py-2 bg-primary text-primary-foreground rounded-md hover:bg-primary/90 transition-colors"
          >
            Back to tasks
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <button
          onClick={() => router.push("/tasks")}
          className="flex items-center space-x-2 text-muted-foreground hover:text-foreground transition-colors mb-4"
        >
          <ArrowLeft className="h-4 w-4" />
          <span className="text-sm">Back to tasks</span>
        </button>
        <h1 className="text-3xl font-bold text-foreground mb-2">Edit Task</h1>
        <p className="text-muted-foreground">
          Update your task details below
        </p>
      </div>

      {/* Form */}
      <div className="bg-card border border-border rounded-lg p-6 shadow-sm">
        <TaskForm
          mode="edit"
          defaultValues={{
            title: task.title,
            description: task.description,
            completed: task.completed,
          }}
          onSubmit={handleSubmit}
          onCancel={handleCancel}
        />
      </div>
    </div>
  );
}