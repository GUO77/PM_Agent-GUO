import { useState } from "react";
import { FileText, Upload, Play, ChevronDown, File, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { cn } from "@/lib/utils";

interface SidebarProps {
  onStartAnalysis: () => void;
  isAnalyzing: boolean;
}

const fileTypes = [".json", ".xlsx", ".pdf", ".docx"];

export function Sidebar({ onStartAnalysis, isAnalyzing }: SidebarProps) {
  const [selectedFile, setSelectedFile] = useState<string | null>(null);
  const [mode, setMode] = useState<"toc" | "tob">("toc");
  const [isDragging, setIsDragging] = useState(false);

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    // Mock file selection
    setSelectedFile("user_feedback_data.json");
  };

  const handleFileClick = () => {
    // Mock file selection
    setSelectedFile("user_feedback_data.json");
  };

  const clearFile = () => {
    setSelectedFile(null);
  };

  return (
    <aside className="w-72 border-r border-border bg-sidebar flex flex-col h-screen sticky top-0">
      {/* Header */}
      <div className="p-6 border-b border-sidebar-border">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl gradient-button flex items-center justify-center">
            <FileText className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-xl font-bold gradient-text">PM Agent</h1>
            <p className="text-xs text-muted-foreground">AI Product Analysis</p>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 p-6 space-y-6 overflow-y-auto">
        {/* File Upload Zone */}
        <div className="space-y-3">
          <label className="text-sm font-medium text-foreground">
            Upload Data
          </label>
          <div
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            onClick={handleFileClick}
            className={cn(
              "border-2 border-dashed rounded-xl p-6 text-center cursor-pointer transition-all duration-200",
              isDragging
                ? "border-primary bg-primary/5"
                : "border-border hover:border-primary/50 hover:bg-muted/50",
              selectedFile && "border-success bg-success/5"
            )}
          >
            {selectedFile ? (
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <File className="w-8 h-8 text-success" />
                  <div className="text-left">
                    <p className="text-sm font-medium text-foreground truncate max-w-[140px]">
                      {selectedFile}
                    </p>
                    <p className="text-xs text-muted-foreground">Ready to analyze</p>
                  </div>
                </div>
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    clearFile();
                  }}
                  className="p-1 rounded-full hover:bg-muted transition-colors"
                >
                  <X className="w-4 h-4 text-muted-foreground" />
                </button>
              </div>
            ) : (
              <>
                <Upload className="w-8 h-8 text-muted-foreground mx-auto mb-3" />
                <p className="text-sm text-muted-foreground mb-2">
                  Drop files here or click to upload
                </p>
                <div className="flex flex-wrap gap-1.5 justify-center">
                  {fileTypes.map((type) => (
                    <span
                      key={type}
                      className="text-xs px-2 py-0.5 rounded-full bg-muted text-muted-foreground"
                    >
                      {type}
                    </span>
                  ))}
                </div>
              </>
            )}
          </div>
        </div>

        {/* Mode Selector */}
        <div className="space-y-3">
          <label className="text-sm font-medium text-foreground">
            Analysis Mode
          </label>
          <Select value={mode} onValueChange={(v) => setMode(v as "toc" | "tob")}>
            <SelectTrigger className="w-full">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="toc">
                <div className="flex items-center gap-2">
                  <span className="text-lg">🎯</span>
                  <div>
                    <p className="font-medium">ToC Mode</p>
                    <p className="text-xs text-muted-foreground">
                      Consumer focus • Dopamine • Simplicity
                    </p>
                  </div>
                </div>
              </SelectItem>
              <SelectItem value="tob">
                <div className="flex items-center gap-2">
                  <span className="text-lg">🏢</span>
                  <div>
                    <p className="font-medium">ToB Mode</p>
                    <p className="text-xs text-muted-foreground">
                      Enterprise focus • Workflow • ROI
                    </p>
                  </div>
                </div>
              </SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>

      {/* Action Button */}
      <div className="p-6 border-t border-sidebar-border">
        <Button
          onClick={onStartAnalysis}
          disabled={!selectedFile || isAnalyzing}
          className="w-full h-12 gradient-button text-white font-semibold text-base hover:opacity-90 transition-opacity disabled:opacity-50"
        >
          {isAnalyzing ? (
            <span className="flex items-center gap-2">
              <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              Analyzing...
            </span>
          ) : (
            <span className="flex items-center gap-2">
              <Play className="w-4 h-4" />
              Start Analysis
            </span>
          )}
        </Button>
      </div>
    </aside>
  );
}
