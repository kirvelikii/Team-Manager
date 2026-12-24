import java.util.*;

class Check {
    static List<Team.Slot> make(String ids) {
        List<Team.Slot> slots = new ArrayList<>();
        for (String id : ids.split("")) slots.add(new Team.Slot(id, slots.size()+1));
        return slots;
    }
    public static void main(String[] args) {
        Team.Rule rule = new Team.Five();
        var pool = Set.of("A","B","C","D","E","F");
        for (String ids : List.of("ABCD","ABCDA","ABCDG","ABCDEF"))
            if (rule.valid(make(ids), pool)) throw new AssertionError(ids);
        var duplicate = make("ABCD");
        duplicate.add(new Team.Slot("E", 4));
        if (rule.valid(duplicate, pool)) throw new AssertionError();
        List<Team.Row> rows = new ArrayList<>();
        for (String ids : List.of("ABCDE","ABCFE")) {
            if (!rule.valid(make(ids), pool)) throw new AssertionError(ids);
            for (var slot : make(ids))
                rows.add(new Team.Row(slot.id(), ids.equals("ABCDE")));
        }
        var result = Team.totals(rows);
        for (String id : new TreeSet<>(pool)) {
            int[] a = result.get(id);
            if (a[0] != ("DF".contains(id) ? 1 : 2)
                    || a[1] != (id.equals("F") ? 0 : 1))
                throw new AssertionError(id);
            System.out.println(id + " " + a[0] + " " + a[1]);
        }
    }
}
