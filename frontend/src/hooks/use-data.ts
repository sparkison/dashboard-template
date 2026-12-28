import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { toast } from "sonner"

import { api } from "@/lib/api"

export const useAuth = () => useQuery({ queryKey: ["auth"], queryFn: api.auth })
export const useEntries = () => useQuery({ queryKey: ["entries"], queryFn: api.entries })

/** A change to the data: refreshes everything after, and says so when it fails. */
export function useChange<V, R>(change: (v: V) => Promise<R>, onDone?: (r: R) => void) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: change,
    onSuccess: async (r) => {
      await qc.invalidateQueries()
      onDone?.(r)
    },
    onError: (e: Error) => toast.error(e.message),
  })
}
