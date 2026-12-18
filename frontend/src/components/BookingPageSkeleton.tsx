import { Skeleton } from "@/components/ui/skeleton"

export const BookingPageSkeleton = () => {
 return (
  <div className="flex flex-col gap-3">
   <Skeleton className="h-8 w-2/3" />
   <Skeleton className="h-4 w-1/3" />
   <Skeleton className="h-4 w-1/2" />
   <div className="mt-4 flex flex-col gap-2">
    <Skeleton className="h-16 w-full" />
    <Skeleton className="h-16 w-full" />
    <Skeleton className="h-16 w-full" />
   </div>
  </div>
 )
}

