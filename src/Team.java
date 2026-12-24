import java.util.*;

class Team {
    record Slot(String id, int role) {}
    record Row(String id, boolean won) {}
    interface Rule {
        boolean valid(List<Slot> slots, Set<String> pool);
    }
    abstract static class LineupRule implements Rule {
        public final boolean valid(List<Slot> s, Set<String> p) {
            return s.size() == 5 && check(s, p);
        }
        abstract boolean check(List<Slot> s, Set<String> p);
    }
    static class Five extends LineupRule {
        boolean check(List<Slot> slots, Set<String> pool) {
            Set<String> ids = new HashSet<>();
            Set<Integer> roles = new HashSet<>();
            for (Slot s : slots) {
                if (!pool.contains(s.id()) || !ids.add(s.id()))
                    return false;
                if (s.role() < 1 || s.role() > 5
                        || !roles.add(s.role())) return false;
            }
            return true;
        }
    }
    static Map<String, int[]> totals(List<Row> rows) {
        Map<String, int[]> out = new HashMap<>();
        for (Row r : rows) {
            int[] a = out.computeIfAbsent(r.id(), k -> new int[2]);
            a[0]++;
            if (r.won()) a[1]++;
        }
        return out;
    }
}
