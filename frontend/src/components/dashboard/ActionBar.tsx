import { Download, FileText } from "lucide-react";
import { Button } from "@/components/ui/button";
import { AnalysisResult } from "@/data/mockData";
import { toast } from "@/hooks/use-toast";
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip";

interface ActionBarProps {
  data: AnalysisResult | null;
  isVisible: boolean;
}

export function ActionBar({ data, isVisible }: ActionBarProps) {
  const handleDownloadJSON = () => {
    if (!data) return;

    const jsonString = JSON.stringify(data, null, 2);
    const blob = new Blob([jsonString], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "pm-agent-analysis.json";
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);

    toast({
      title: "Download Complete",
      description: "Analysis data exported as JSON successfully.",
    });
  };

  const handleExportPDF = () => {
    toast({
      title: "Coming Soon",
      description: "PDF export functionality will be available in the next release.",
      variant: "default",
    });
  };

  return (
    <div
      className={`fixed bottom-0 left-72 right-0 bg-card/80 backdrop-blur-lg border-t border-border p-4 transition-all duration-500 ${
        isVisible ? "translate-y-0 opacity-100" : "translate-y-full opacity-0"
      }`}
    >
      <div className="max-w-4xl mx-auto flex items-center justify-between">
        <div className="flex items-center gap-2 text-sm text-muted-foreground">
          <span className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-success animate-pulse" />
            Analysis complete
          </span>
          <span className="text-border">•</span>
          <span>{data?.analysis_summary.length || 0} pain points identified</span>
        </div>

        <div className="flex items-center gap-3">
          <Button
            variant="outline"
            onClick={handleDownloadJSON}
            disabled={!data}
            className="gap-2"
          >
            <Download className="w-4 h-4" />
            Download JSON
          </Button>

          <Tooltip>
            <TooltipTrigger asChild>
              <Button
                onClick={handleExportPDF}
                disabled={!data}
                className="gap-2 gradient-button text-white hover:opacity-90"
              >
                <FileText className="w-4 h-4" />
                Export PDF
              </Button>
            </TooltipTrigger>
            <TooltipContent>
              <p>PDF export coming soon</p>
            </TooltipContent>
          </Tooltip>
        </div>
      </div>
    </div>
  );
}
