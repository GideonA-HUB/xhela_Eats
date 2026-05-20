import { FormEvent, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { login } from "@/lib/api";

export default function LoginPage() {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const [phone, setPhone] = useState("08000000002");
  const [password, setPassword] = useState("customer123");
  const [error, setError] = useState("");

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    try {
      await login(phone, password);
      navigate(params.get("next") || "/restaurants");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    }
  }

  return (
    <form onSubmit={onSubmit} className="max-w-sm mx-auto px-4 py-12 space-y-4">
      <h1 className="text-2xl font-bold">Sign in</h1>
      <input
        className="w-full border rounded-lg px-3 py-2"
        placeholder="Phone"
        value={phone}
        onChange={(e) => setPhone(e.target.value)}
        required
      />
      <input
        type="password"
        className="w-full border rounded-lg px-3 py-2"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        required
      />
      {error && <p className="text-rust text-sm">{error}</p>}
      <button type="submit" className="btn-primary w-full">
        Sign in
      </button>
      <p className="text-sm text-center">
        No account? <Link to="/register" className="text-orange font-medium">Register</Link>
      </p>
    </form>
  );
}
