import { useEffect, useState } from "react";
import { thinkingSteps } from "@/data/mockData";
import { cn } from "@/lib/utils";
import { Check } from "lucide-react";

interface ThinkingChainProps {
  isActive: boolean;
  onComplete: () => void;
}

export function ThinkingChain({ isActive, onComplete }: ThinkingChainProps) {
  const [visibleSteps, setVisibleSteps] = useState<number[]>([]);
  const [completedSteps, setCompletedSteps] = useState<number[]>([]);

  useEffect(() => {
    if (!isActive) {
      setVisibleSteps([]);
      setCompletedSteps([]);
      return;
    }

    // Show steps sequentially
    thinkingSteps.forEach((step, index) => {
      setTimeout(() => {
        setVisibleSteps((prev) => [...prev, step.id]);
      }, step.delay);

      // Mark as complete after a short delay
      setTimeout(() => {
        setCompletedSteps((prev) => [...prev, step.id]);
        if (index === thinkingSteps.length - 1) {
          setTimeout(onComplete, 500);
        }
      }, step.delay + 600);
    });
  }, [isActive, onComplete]);

  if (!isActive && visibleSteps.length === 0) {
    return (
      <div className="rounded-xl border border-border bg-card p-6">
        <h2 className="text-lg font-semibold text-foreground mb-4">
          🧠 Agent Thinking Chain
        </h2>
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <div
              key={i}
              className="h-12 rounded-lg bg-muted skeleton-shimmer"
            />
          ))}
        </div>
        <p className="text-sm text-muted-foreground text-center mt-4">
          Start analysis to see the AI thinking process
        </p>
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-border bg-card p-6">
      <h2 className="text-lg font-semibold text-foreground mb-4">
        🧠 Agent Thinking Chain
      </h2>
      <div className="space-y-3">
        {thinkingSteps.map((step) => {
          const isVisible = visibleSteps.includes(step.id);
          const isCompleted = completedSteps.includes(step.id);

          return (
            <div
              key={step.id}
              className={cn(
                "flex items-center gap-3 p-3 rounded-lg border transition-all duration-300",
                isVisible ? "opacity-100 translate-y-0" : "opacity-0 translate-y-2",
                isCompleted
                  ? "border-success/30 bg-success/5"
                  : "border-border bg-muted/50"
              )}
              style={{
                transitionDelay: `${step.delay}ms`,
              }}
            >
              <div
                className={cn(
                  "w-8 h-8 rounded-full flex items-center justify-center text-lg transition-all duration-300",
                  isCompleted ? "bg-success text-white" : "bg-muted"
                )}
              >
                {isCompleted ? (
                  <Check className="w-4 h-4" />
                ) : (
                  <span className={isVisible ? "animate-pulse-soft" : ""}>
                    {step.emoji}
                  </span>
                )}
              </div>
              <span
                className={cn(
                  "text-sm font-medium transition-colors duration-300",
                  isCompleted ? "text-success" : "text-foreground"
                )}
              >
                {step.text}
              </span>
              {isVisible && !isCompleted && (
                <div className="ml-auto flex gap-1">
                  <span className="w-1.5 h-1.5 rounded-full bg-primary animate-pulse" style={{ animationDelay: "0ms" }} />
                  <span className="w-1.5 h-1.5 rounded-full bg-primary animate-pulse" style={{ animationDelay: "200ms" }} />
                  <span className="w-1.5 h-1.5 rounded-full bg-primary animate-pulse" style={{ animationDelay: "400ms" }} />
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
