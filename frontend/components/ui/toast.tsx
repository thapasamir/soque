import { toast } from "sonner";

// Re-export sonner toast for consistency
export { toast } from "sonner";

// Custom toast variants for common use cases
export const showSuccessToast = (message: string) => {
  return toast.success(message, {
    duration: 4000,
  });
};

export const showErrorToast = (message: string) => {
  return toast.error(message, {
    duration: 5000,
  });
};

export const showInfoToast = (message: string) => {
  return toast.info(message, {
    duration: 4000,
  });
};

export const showWarningToast = (message: string) => {
  return toast.warning(message, {
    duration: 4000,
  });
};

export const showLoadingToast = (message: string) => {
  return toast.loading(message);
};

export const dismissToast = (toastId: string | number) => {
  toast.dismiss(toastId);
};
