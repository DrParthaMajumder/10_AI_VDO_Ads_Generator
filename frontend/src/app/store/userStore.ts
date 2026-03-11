import { create } from 'zustand';

export type UserDetails = {
  id: string;
  clerk_id: string;
  email: string;
  first_name?: string;
  last_name?: string;
  image_url?: string;
  created_at?: string;
  updated_at?: string;
};

type UserStore = {
  users: UserDetails[];
  setUsers: (users: UserDetails[]) => void;
  getUserByEmail: (email: string) => UserDetails | undefined;
  getUserByClerkId: (clerk_id: string) => UserDetails | undefined;
  getUserById: (id: string) => UserDetails | undefined;
};

export const useUserStore = create<UserStore>((set, get) => ({
  users: [],
  setUsers: (users) => set({ users }),
  getUserByEmail: (email) => get().users.find(u => u.email === email),
  getUserByClerkId: (clerk_id) => get().users.find(u => u.clerk_id === clerk_id),
  getUserById: (id) => get().users.find(u => u.id === id),
}));
