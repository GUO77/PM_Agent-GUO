import { PRDDocument } from "@/data/mockData";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { BookOpen, Users, ListChecks, CheckCircle2 } from "lucide-react";
import { cn } from "@/lib/utils";

interface PRDPreviewProps {
  prd: PRDDocument | null;
  isVisible: boolean;
}

export function PRDPreview({ prd, isVisible }: PRDPreviewProps) {
  if (!isVisible || !prd) {
    return (
      <div className="rounded-xl border border-border bg-card p-6">
        <h2 className="text-lg font-semibold text-foreground mb-4">
          📄 PRD Document Preview
        </h2>
        <div className="space-y-4">
          <div className="h-10 w-2/3 rounded-lg bg-muted skeleton-shimmer" />
          <div className="h-32 rounded-lg bg-muted skeleton-shimmer" />
          <div className="h-24 rounded-lg bg-muted skeleton-shimmer" />
        </div>
        <p className="text-sm text-muted-foreground text-center mt-4">
          Generated PRD will appear here
        </p>
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-border bg-card p-6 opacity-0 animate-fade-in" style={{ animationDelay: "200ms", animationFillMode: "forwards" }}>
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold text-foreground">
          📄 PRD Document Preview
        </h2>
        <span className="text-xs px-3 py-1 rounded-full bg-success/10 text-success font-medium">
          Auto-generated
        </span>
      </div>

      {/* Document Title */}
      <div className="mb-6 p-4 rounded-lg bg-gradient-to-r from-primary/10 to-blue-500/10 border border-primary/20">
        <h3 className="text-xl font-bold text-foreground">{prd.title}</h3>
      </div>

      <Tabs defaultValue="background" className="w-full">
        <TabsList className="grid w-full grid-cols-4 mb-4">
          <TabsTrigger value="background" className="flex items-center gap-1.5 text-xs">
            <BookOpen className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Background</span>
          </TabsTrigger>
          <TabsTrigger value="stories" className="flex items-center gap-1.5 text-xs">
            <Users className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">User Stories</span>
          </TabsTrigger>
          <TabsTrigger value="requirements" className="flex items-center gap-1.5 text-xs">
            <ListChecks className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Requirements</span>
          </TabsTrigger>
          <TabsTrigger value="criteria" className="flex items-center gap-1.5 text-xs">
            <CheckCircle2 className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Acceptance</span>
          </TabsTrigger>
        </TabsList>

        <TabsContent value="background" className="mt-0">
          <div className="p-4 rounded-lg bg-muted/30 border border-border">
            <p className="text-sm text-foreground leading-relaxed">{prd.background}</p>
          </div>
        </TabsContent>

        <TabsContent value="stories" className="mt-0">
          <div className="space-y-3">
            {prd.user_stories.map((story, index) => (
              <div
                key={index}
                className={cn(
                  "p-4 rounded-lg border border-border bg-muted/30 opacity-0 animate-fade-in"
                )}
                style={{ animationDelay: `${index * 100}ms`, animationFillMode: "forwards" }}
              >
                <div className="flex items-start gap-3">
                  <span className="flex-shrink-0 w-6 h-6 rounded-full bg-primary/10 text-primary text-xs font-bold flex items-center justify-center">
                    {index + 1}
                  </span>
                  <p className="text-sm text-foreground">{story}</p>
                </div>
              </div>
            ))}
          </div>
        </TabsContent>

        <TabsContent value="requirements" className="mt-0">
          <div className="rounded-lg border border-border overflow-hidden">
            <Table>
              <TableHeader>
                <TableRow className="bg-muted/50">
                  <TableHead className="w-24 font-semibold">ID</TableHead>
                  <TableHead className="w-40 font-semibold">Name</TableHead>
                  <TableHead className="font-semibold">Description</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {prd.functional_requirements.map((req, index) => (
                  <TableRow
                    key={req.id}
                    className={cn(
                      "opacity-0 animate-fade-in"
                    )}
                    style={{ animationDelay: `${index * 100}ms`, animationFillMode: "forwards" }}
                  >
                    <TableCell className="font-mono text-xs text-primary font-medium">
                      {req.id}
                    </TableCell>
                    <TableCell className="font-medium">{req.name}</TableCell>
                    <TableCell className="text-muted-foreground text-sm">
                      {req.description}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        </TabsContent>

        <TabsContent value="criteria" className="mt-0">
          <div className="space-y-2">
            {prd.acceptance_criteria.map((criterion, index) => (
              <div
                key={index}
                className={cn(
                  "flex items-center gap-3 p-3 rounded-lg border border-border bg-success/5 opacity-0 animate-fade-in"
                )}
                style={{ animationDelay: `${index * 100}ms`, animationFillMode: "forwards" }}
              >
                <CheckCircle2 className="w-5 h-5 text-success flex-shrink-0" />
                <p className="text-sm text-foreground">{criterion}</p>
              </div>
            ))}
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
}
