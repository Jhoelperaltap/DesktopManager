"use client"

import { createContext, useContext, useState, useEffect, type ReactNode } from "react"
import { apiClient } from "../lib/api"

interface User {
  id: string
  email: string
  role: string
  mfa_enabled: boolean
}

interface AuthContextType {
  user: User | null
  token: string | null
  login: (email: string, password: string) => Promise<void>
  verifyMFA: (code: string) => Promise<void>
  logout: () => void
  isAuthenticated: boolean
  isLoading: boolean
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [token, setToken] = useState<string | null>(localStorage.getItem("token"))
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    if (token) {
      apiClient.defaults.headers.common["Authorization"] = `Bearer ${token}`
      fetchUser()
    } else {
      setIsLoading(false)
    }
  }, [token])

  const fetchUser = async () => {
    try {
      const response = await apiClient.get("/api/accounts/me/")
      setUser(response.data)
    } catch (error) {
      console.error("Failed to fetch user:", error)
      logout()
    } finally {
      setIsLoading(false)
    }
  }

  const login = async (email: string, password: string) => {
    const response = await apiClient.post("/api/accounts/login/", { email, password })

    if (response.data.requires_mfa) {
      // Store temporary token for MFA verification
      sessionStorage.setItem("mfa_temp_token", response.data.temp_token)
      throw new Error("MFA_REQUIRED")
    }

    const { access, user: userData } = response.data
    setToken(access)
    setUser(userData)
    localStorage.setItem("token", access)
  }

  const verifyMFA = async (code: string) => {
    const tempToken = sessionStorage.getItem("mfa_temp_token")
    const response = await apiClient.post("/api/accounts/mfa/verify/", {
      token: tempToken,
      code,
    })

    const { access, user: userData } = response.data
    setToken(access)
    setUser(userData)
    localStorage.setItem("token", access)
    sessionStorage.removeItem("mfa_temp_token")
  }

  const logout = () => {
    setUser(null)
    setToken(null)
    localStorage.removeItem("token")
    delete apiClient.defaults.headers.common["Authorization"]
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        login,
        verifyMFA,
        logout,
        isAuthenticated: !!user,
        isLoading,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) throw new Error("useAuth must be used within AuthProvider")
  return context
}
