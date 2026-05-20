import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { useSiteSettings } from "@/context/SiteSettingsContext";

export default function LandingPage() {
  const { settings } = useSiteSettings();

  return (
    <section className="relative overflow-hidden">
      <motion.div
        className="absolute -top-32 -right-32 h-96 w-96 rounded-full bg-primary/30 blur-3xl"
        animate={{ scale: [1, 1.1, 1], opacity: [0.4, 0.6, 0.4] }}
        transition={{ duration: 6, repeat: Infinity }}
      />
      <motion.div
        className="absolute top-40 -left-20 h-64 w-64 rounded-full bg-orange/20 blur-3xl"
        animate={{ y: [0, 20, 0] }}
        transition={{ duration: 5, repeat: Infinity }}
      />

      <div className="relative max-w-6xl mx-auto px-4 pt-12 pb-28 md:pt-20">
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7 }}
          className="max-w-2xl"
        >
          <span className="inline-flex items-center gap-2 rounded-full bg-primary/25 px-4 py-1.5 text-xs font-bold uppercase tracking-widest text-cocoa border border-primary/40">
            {settings?.tagline ?? "Warri · Delta State"}
          </span>
          <h1 className="mt-6 text-4xl md:text-6xl font-extrabold leading-[1.1] text-cocoa">
            {settings?.hero_title ?? (
              <>
                Fast food.{" "}
                <span className="bg-gradient-to-r from-primary-dark via-primary to-orange bg-clip-text text-transparent">
                  Trusted
                </span>{" "}
                logistics.
              </>
            )}
          </h1>
          <p className="mt-6 text-lg text-cocoa/75 leading-relaxed">
            {settings?.hero_subtitle}
          </p>
          <div className="mt-10 flex flex-wrap gap-4">
            <Link to="/restaurants" className="btn-primary text-lg shadow-glow">
              Order now →
            </Link>
            <Link to="/register" className="btn-ghost">
              Create free account
            </Link>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.35, duration: 0.6 }}
          className="mt-20 grid sm:grid-cols-3 gap-5 max-w-2xl"
        >
          {[
            { n: "5+", l: "Warri partners", icon: "🍽️" },
            { n: "~45m", l: "Avg delivery", icon: "⚡" },
            { n: "Live", l: "Order tracking", icon: "📍" },
          ].map((s, i) => (
            <div
              key={s.l}
              className="card p-5 text-center hover:shadow-glow transition-shadow"
              style={{ animationDelay: `${i * 0.1}s` }}
            >
              <span className="text-2xl">{s.icon}</span>
              <p className="text-2xl font-extrabold text-primary-dark mt-2">{s.n}</p>
              <p className="text-xs font-medium text-cocoa/60 uppercase tracking-wide">{s.l}</p>
            </div>
          ))}
        </motion.div>
      </div>
    </section>
  );
}
