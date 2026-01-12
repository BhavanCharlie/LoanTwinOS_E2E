/**
 * Feature Flag Client Utilities
 * Provides client-side feature flag checking.
 */

export const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://127.0.0.1:8005";

export interface FeatureFlag {
  flag_name: string;
  enabled: boolean;
  workspace_id?: number;
  description?: string;
}

export async function checkFeatureFlag(
  flagName: string,
  workspaceId?: number
): Promise<boolean> {
  try {
    const params = workspaceId ? `?workspace_id=${workspaceId}` : "";
    const res = await fetch(`${API_BASE}/api/features/${flagName}${params}`);
    if (!res.ok) return false;
    const data = await res.json();
    return data.enabled === true;
  } catch (e) {
    console.error("Feature flag check failed:", e);
    return false;
  }
}

export async function listFeatureFlags(): Promise<FeatureFlag[]> {
  try {
    const res = await fetch(`${API_BASE}/api/features`);
    if (!res.ok) return [];
    return await res.json();
  } catch (e) {
    console.error("Failed to list feature flags:", e);
    return [];
  }
}

// Hook for React components
export function useFeatureFlag(flagName: string, workspaceId?: number) {
  const [enabled, setEnabled] = React.useState(false);
  const [loading, setLoading] = React.useState(true);

  React.useEffect(() => {
    checkFeatureFlag(flagName, workspaceId).then((result) => {
      setEnabled(result);
      setLoading(false);
    });
  }, [flagName, workspaceId]);

  return { enabled, loading };
}

// Import React for the hook
import React from "react";


