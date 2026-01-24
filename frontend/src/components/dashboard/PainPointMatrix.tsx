import { PainPoint } from "@/data/mockData";
import { PainPointCard } from "./PainPointCard";

interface PainPointMatrixProps {
  painPoints: PainPoint[];
  isVisible: boolean;
}

export function PainPointMatrix({ painPoints, isVisible }: PainPointMatrixProps) {
  if (!isVisible) {
    return (
      <div className="rounded-xl border border-border bg-card p-6">
        <h2 className="text-lg font-semibold text-foreground mb-4">
          🎯 Pain Point Analysis Matrix
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div
              key={i}
              className="h-40 rounded-xl bg-muted skeleton-shimmer"
            />
          ))}
        </div>
        <p className="text-sm text-muted-foreground text-center mt-4">
          Pain points will appear here after analysis
        </p>
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-border bg-card p-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold text-foreground">
          🎯 Pain Point Analysis Matrix
        </h2>
        <div className="flex items-center gap-3 text-xs">
          <span className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-priority-p0" />
            Critical
          </span>
          <span className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-priority-p1" />
            High
          </span>
          <span className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-priority-p2" />
            Medium
          </span>
        </div>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {painPoints.map((painPoint, index) => (
          <PainPointCard key={painPoint.id} painPoint={painPoint} index={index} />
        ))}
      </div>
    </div>
  );
}
