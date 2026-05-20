/** DexiRush brand loader — golden snake wave animation */

interface SnakeLoaderProps {
  size?: "sm" | "md" | "lg";
  label?: string;
  className?: string;
}

const sizes = { sm: 48, md: 72, lg: 96 };

export default function SnakeLoader({ size = "md", label, className = "" }: SnakeLoaderProps) {
  const dim = sizes[size];

  return (
    <div
      className={`flex flex-col items-center justify-center gap-4 ${className}`}
      role="status"
      aria-label={label || "Loading"}
    >
      <svg
        width={dim}
        height={dim}
        viewBox="0 0 100 100"
        className="refresh-orbit"
        aria-hidden
      >
        <defs>
          <linearGradient id="snakeGrad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#ffd54f" />
            <stop offset="45%" stopColor="#f5b800" />
            <stop offset="75%" stopColor="#e85d04" />
            <stop offset="100%" stopColor="#9d0208" />
          </linearGradient>
        </defs>
        <path
          className="snake-loader-path"
          stroke="url(#snakeGrad)"
          d="M 10 50 Q 25 15, 40 50 T 70 50 T 90 50"
        />
        <path
          className="snake-loader-path"
          stroke="url(#snakeGrad)"
          style={{ animationDelay: "0.3s", opacity: 0.6 }}
          d="M 10 55 Q 30 80, 50 55 T 90 55"
        />
      </svg>
      {label && <p className="text-sm font-medium text-cocoa/70 animate-pulse">{label}</p>}
    </div>
  );
}
