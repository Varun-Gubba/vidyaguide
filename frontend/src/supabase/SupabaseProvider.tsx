import React, { createContext, useContext, useEffect, useState } from "react";
import { Session } from "@supabase/supabase-js";
import { supabase } from "./SupaClient";

interface SupabaseContextValue {
  session: Session | null;
  loading: boolean;
}

const SupabaseContext = createContext<SupabaseContextValue>({
  session: null,
  loading: true
});

export const SupabaseProvider = ({ children }: { children: React.ReactNode }) => {
  const [session, setSession] = useState<Session | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const getSession = async () => {
      const { data, error } = await supabase.auth.getSession();
      if (!error) {
        setSession(data.session);
      }
      setLoading(false);
    };
    void getSession();

    const { data: listener } = supabase.auth.onAuthStateChange((_event, newSession) => {
      setSession(newSession);
    });

    return () => {
      listener.subscription.unsubscribe();
    };
  }, []);

  return <SupabaseContext.Provider value={{ session, loading }}>{children}</SupabaseContext.Provider>;
};

export const useSupabaseContext = () => useContext(SupabaseContext);

