import { cn } from "@/lib/utils";
import { CheckCircle2, Circle, Loader2 } from "lucide-react";

interface ThinkingTimelineProps {
  steps: Array<{
    id: number;
    text: string;
    completed: boolean;
    inProgress?: boolean;
  }>;
  isComplete: boolean;
}

export function ThinkingTimeline({ steps, isComplete }: ThinkingTimelineProps) {
  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2">
        <span className="text-sm font-medium text-foreground">分析思考过程</span>
        {!isComplete && (
          <div className="flex items-center gap-1.5">
            <Loader2 className="w-3.5 h-3.5 text-primary animate-spin" />
            <span className="text-xs text-muted-foreground">分析思考中</span>
          </div>
        )}
        {isComplete && (
          <div className="flex items-center gap-1.5">
            <CheckCircle2 className="w-3.5 h-3.5 text-success" />
            <span className="text-xs text-success">分析思考结束</span>
          </div>
        )}
      </div>
      
      <div className="relative pl-6">
        {/* Timeline line */}
        <div className="absolute left-2 top-0 bottom-0 w-0.5 bg-border" />
        
        <div className="space-y-4">
          {steps.map((step, index) => (
            <div key={step.id} className="relative flex items-start gap-3">
              {/* Timeline dot */}
              <div className="absolute left-[-22px] top-1">
                {step.completed ? (
                  <CheckCircle2 className="w-4 h-4 text-success bg-background rounded-full" />
                ) : step.inProgress ? (
                  <Loader2 className="w-4 h-4 text-primary animate-spin bg-background rounded-full" />
                ) : (
                  <Circle className="w-4 h-4 text-muted-foreground bg-background rounded-full" />
                )}
              </div>
              
              {/* Step content */}
              <div className={cn(
                "flex-1 pt-0.5",
                step.completed && "opacity-100",
                !step.completed && !step.inProgress && "opacity-50"
              )}>
                <div className="text-xs text-muted-foreground mb-1">
                  步骤 {index + 1}
                </div>
                <div className="text-sm text-foreground">
                  {step.text}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
