import { PainPoint } from "@/data/mockData";
import { cn } from "@/lib/utils";
import { AlertTriangle, AlertCircle, Info } from "lucide-react";

interface PainPointCardProps {
  painPoint: PainPoint;
  index: number;
}

const priorityConfig = {
  P0: {
    border: "border-priority-p0/50",
    bg: "bg-priority-p0/5",
    badge: "bg-priority-p0 text-priority-p0-foreground",
    icon: AlertTriangle,
    label: "Critical",
  },
  P1: {
    border: "border-priority-p1/50",
    bg: "bg-priority-p1/5",
    badge: "bg-priority-p1 text-priority-p1-foreground",
    icon: AlertCircle,
    label: "High",
  },
  P2: {
    border: "border-priority-p2/50",
    bg: "bg-muted/50",
    badge: "bg-priority-p2 text-priority-p2-foreground",
    icon: Info,
    label: "Medium",
  },
};

export function PainPointCard({ painPoint, index }: PainPointCardProps) {
  const config = priorityConfig[painPoint.priority];
  const Icon = config.icon;

  return (
    <div
      className={cn(
        "rounded-xl border-2 p-5 transition-all duration-300 hover:shadow-lg hover:-translate-y-1 cursor-pointer opacity-0 animate-fade-in",
        config.border,
        config.bg
      )}
      style={{ animationDelay: `${index * 150}ms`, animationFillMode: "forwards" }}
    >
      {/* Header */}
      <div className="flex items-start justify-between gap-3 mb-4">
        <div className="flex items-center gap-2">
          <Icon className={cn("w-5 h-5", painPoint.priority === "P0" ? "text-priority-p0" : painPoint.priority === "P1" ? "text-priority-p1" : "text-priority-p2")} />
          <h3 className="font-semibold text-foreground">{painPoint.pain_point}</h3>
        </div>
        <span className={cn("px-2.5 py-1 rounded-full text-xs font-bold", config.badge)}>
          {painPoint.priority}
        </span>
      </div>

      {/* Root Cause */}
      <div className="mb-3">
        <p className="text-xs font-medium text-muted-foreground uppercase tracking-wide mb-1">
          Root Cause
        </p>
        <p className="text-sm text-foreground">{painPoint.root_cause}</p>
      </div>

      {/* Scenario */}
      <div className="p-3 rounded-lg bg-background/50 border border-border/50">
        <p className="text-xs font-medium text-muted-foreground uppercase tracking-wide mb-1">
          Scenario
        </p>
        <p className="text-sm text-muted-foreground italic">"{painPoint.scenario}"</p>
      </div>
    </div>
  );
}
