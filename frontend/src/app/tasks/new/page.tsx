"use client";

import { useRouter } from "next/navigation";
import { TaskForm, TaskFormData } from "@/components/task-form";
import { toast } from "sonner";
import { apiClient } from "@/lib/api";
import { ArrowLeft } from "lucide-react";

export default function NewTaskPage() {
  const router = useRouter();

  const handleSubmit = async (data: TaskFormData) => {
    try {
      // TODO: Replace with actual API call
      // await apiClient.post("/tasks", data);

      // Simulate API call
      await new Promise((resolve) => setTimeout(resolve, 500));

      toast.success("Task created successfully!");
      router.push("/tasks");
    } catch (error: any) {
      toast.error(error.message || "Failed to create task");
      throw error;
    }
  };

  const handleCancel = () => {
    router.push("/tasks");
  };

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
        <h1 className="text-3xl font-bold text-foreground mb-2">
          Create New Task
        </h1>
        <p className="text-muted-foreground">
          Add a new task to your todo list
        </p>
      </div>

      {/* Form */}
      <div className="bg-card border border-border rounded-lg p-6 shadow-sm">
        <TaskForm mode="create" onSubmit={handleSubmit} onCancel={handleCancel} />
      </div>
    </div>
  );
}