import { FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { login, registerCustomer } from "@/lib/api";

export default function RegisterPage() {
  const navigate = useNavigate();
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    try {
      await registerCustomer({ phone, password });
      await login(phone, password);
      navigate("/restaurants");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Registration failed");
    }
  }

  return (
    <form onSubmit={onSubmit} className="max-w-sm mx-auto px-4 py-12 space-y-4">
      <h1 className="text-2xl font-bold">Create account</h1>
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
        placeholder="Password (min 8)"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        minLength={8}
        required
      />
      {error && <p className="text-rust text-sm">{error}</p>}
      <button type="submit" className="btn-primary w-full">
        Register
      </button>
      <p className="text-sm text-center">
        Have an account? <Link to="/login" className="text-orange font-medium">Sign in</Link>
      </p>
    </form>
  );
}
