import java.lang.reflect.*;
import java.util.*;

/**
 * Dispatch for `design` problems (LRU Cache, Min Stack, Trie, ...). The test
 * data is an op-sequence, so the arity is only known at runtime — reflection is
 * the honest tool here. Matching is by name + arg count; Method.invoke handles
 * the unboxing, which is why Integer args bind fine to int parameters.
 *
 * Methods are searched up the class hierarchy, not just on the class itself:
 * the well-known `class LRUCache extends LinkedHashMap` solution inherits put()
 * from HashMap, and getDeclaredMethods() alone would reject it as missing.
 */
public final class OpsRunner {
    public static Object construct(Class<?> cls, Object[] args) throws Exception {
        for (Constructor<?> c : cls.getDeclaredConstructors()) {
            if (c.getParameterCount() == args.length) {
                c.setAccessible(true);
                return c.newInstance(coerce(c.getParameterTypes(), args));
            }
        }
        throw new NoSuchMethodException(
            cls.getSimpleName() + " has no constructor taking " + args.length + " argument(s)");
    }

    public static Object call(Object target, String name, Object[] args) throws Exception {
        Method m = find(target.getClass(), name, args.length);
        Object r = m.invoke(target, coerce(m.getParameterTypes(), args));
        return m.getReturnType() == void.class ? null : r;
    }

    /**
     * Runs a whole op-sequence read from a bulk file. Used for long sequences,
     * which cannot be inlined into Main.java (javac caps a method at 64 KB of
     * bytecode) and which are what make a design problem's complexity testable.
     * Method lookups are cached so the dispatch cost stays flat per call.
     */
    public static List<Object> run(Class<?> cls, String ctorName, List<Object[]> ops)
            throws Exception {
        List<Object> outs = new ArrayList<>(ops.size());
        Map<String, Method> cache = new HashMap<>();
        Object obj = null;
        for (Object[] op : ops) {
            String name = (String) op[0];
            Object[] args = Arrays.copyOfRange(op, 1, op.length);
            if (name.equals(ctorName)) {
                obj = construct(cls, args);
                outs.add(null);
                continue;
            }
            String key = name + "/" + args.length;
            Method m = cache.get(key);
            if (m == null) {
                m = find(obj.getClass(), name, args.length);
                cache.put(key, m);
            }
            Object r = m.invoke(obj, coerce(m.getParameterTypes(), args));
            outs.add(m.getReturnType() == void.class ? null : r);
        }
        return outs;
    }

    /** Most-derived match first, so a subclass override wins over its parent. */
    private static Method find(Class<?> cls, String name, int arity) throws NoSuchMethodException {
        for (Class<?> c = cls; c != null && c != Object.class; c = c.getSuperclass()) {
            for (Method m : c.getDeclaredMethods()) {
                if (m.getName().equals(name) && m.getParameterCount() == arity && !m.isBridge()) {
                    m.setAccessible(true);
                    return m;
                }
            }
        }
        throw new NoSuchMethodException(
            "no method " + name + " taking " + arity + " argument(s) on " + cls.getSimpleName());
    }

    /** Narrows boxed numbers to whatever primitive the signature actually wants. */
    private static Object[] coerce(Class<?>[] want, Object[] got) {
        Object[] out = Arrays.copyOf(got, got.length);
        for (int i = 0; i < out.length; i++) {
            if (!(out[i] instanceof Number n)) continue;
            Class<?> w = want[i];
            if (w == double.class || w == Double.class) out[i] = n.doubleValue();
            else if (w == long.class || w == Long.class) out[i] = n.longValue();
            else if (w == int.class || w == Integer.class) out[i] = n.intValue();
        }
        return out;
    }

    private OpsRunner() {}
}
