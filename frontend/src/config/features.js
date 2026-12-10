import {
  Home,
  Shirt,
  PlusCircle,
  Sparkles,
  CalendarDays,
  User,
} from "lucide-react";
import { strings } from "../content/strings";

/**
 * Central route and navigation registry.
 * Deferred modules (live weather, packing lists, admin) can be enabled by
 * registering a route and nav entry here.
 */
export const FEATURE_FLAGS = {
  liveWeather: false, // Deferred (FR-06.1, FR-06.4)
  packingLists: false, // Deferred (FR-09)
  adminConsole: false, // Deferred (FR-10)
};

export const NAV_ITEMS = [
  {
    id: "dashboard",
    path: "/",
    label: strings.nav.dashboard,
    icon: Home,
    showInNav: true,
  },
  {
    id: "wardrobe",
    path: "/wardrobe",
    label: strings.nav.wardrobe,
    icon: Shirt,
    showInNav: true,
  },
  {
    id: "upload",
    path: "/upload",
    label: strings.nav.upload,
    icon: PlusCircle,
    showInNav: true,
  },
  {
    id: "recommend",
    path: "/recommend",
    label: strings.nav.recommend,
    icon: Sparkles,
    showInNav: true,
  },
  {
    id: "history",
    path: "/history",
    label: strings.nav.history,
    icon: CalendarDays,
    showInNav: true,
  },
  {
    id: "profile",
    path: "/profile",
    label: strings.nav.profile,
    icon: User,
    showInNav: true,
  },
];
