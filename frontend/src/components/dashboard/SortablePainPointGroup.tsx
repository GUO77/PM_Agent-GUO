import { useSortable } from "@dnd-kit/sortable";
import { CSS } from "@dnd-kit/utilities";
import { PainPointGroup } from "./PainPointGroup";
import { PainPoint, FunctionalRequirement } from "@/data/mockData";

interface SortablePainPointGroupProps {
  painPoint: PainPoint;
  functionalRequirements: FunctionalRequirement[];
  index: number;
  onPainPointCheckChange: (painPointId: string, checked: boolean) => void;
  onRequirementCheckChange: (requirementId: string, checked: boolean) => void;
}

export function SortablePainPointGroup({
  painPoint,
  functionalRequirements,
  index,
  onPainPointCheckChange,
  onRequirementCheckChange,
}: SortablePainPointGroupProps) {
  const {
    attributes,
    listeners,
    setNodeRef,
    transform,
    transition,
    isDragging,
  } = useSortable({ id: painPoint.id });

  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
  };

  return (
    <div ref={setNodeRef} style={style}>
      <PainPointGroup
        painPoint={painPoint}
        functionalRequirements={functionalRequirements}
        index={index}
        onPainPointCheckChange={onPainPointCheckChange}
        onRequirementCheckChange={onRequirementCheckChange}
        isDragging={isDragging}
        attributes={attributes}
        listeners={listeners}
      />
    </div>
  );
}
