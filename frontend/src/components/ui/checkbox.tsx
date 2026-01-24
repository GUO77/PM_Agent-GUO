import * as React from "react";
import * as CheckboxPrimitive from "@radix-ui/react-checkbox";
import { Check, Minus } from "lucide-react";

import { cn } from "@/lib/utils";

const Checkbox = React.forwardRef<
  React.ElementRef<typeof CheckboxPrimitive.Root>,
  React.ComponentPropsWithoutRef<typeof CheckboxPrimitive.Root> & {
    indeterminate?: boolean;
  }
>(({ className, indeterminate, ...props }, ref) => {
  const internalRef = React.useRef<HTMLButtonElement>(null);
  const combinedRef = React.useCallback(
    (node: HTMLButtonElement | null) => {
      internalRef.current = node;
      if (typeof ref === 'function') {
        ref(node);
      } else if (ref) {
        ref.current = node;
      }
    },
    [ref]
  );

  React.useEffect(() => {
    if (internalRef.current) {
      internalRef.current.indeterminate = indeterminate || false;
    }
  }, [indeterminate]);

  // 当indeterminate为true时，需要设置checked为true以便显示Indicator
  // 但需要从props中解构checked，避免覆盖
  const { checked, ...restProps } = props;
  const checkedState = indeterminate ? true : checked;

  return (
    <CheckboxPrimitive.Root
      ref={combinedRef}
      className={cn(
        "peer h-4 w-4 shrink-0 rounded-sm border border-primary ring-offset-background data-[state=checked]:bg-primary data-[state=checked]:text-primary-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50",
        indeterminate && "bg-primary text-primary-foreground border-primary",
        className,
      )}
      checked={checkedState}
      {...restProps}
    >
      {/* 当indeterminate为true时，Indicator会显示（因为checked为true），然后显示Minus图标 */}
      <CheckboxPrimitive.Indicator className={cn("flex items-center justify-center text-current")}>
        {indeterminate ? (
          <Minus className="h-4 w-4 stroke-[2.5]" />
        ) : checkedState ? (
          <Check className="h-4 w-4" />
        ) : null}
      </CheckboxPrimitive.Indicator>
    </CheckboxPrimitive.Root>
  );
});
Checkbox.displayName = CheckboxPrimitive.Root.displayName;

export { Checkbox };
