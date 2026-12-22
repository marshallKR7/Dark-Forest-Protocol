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
     * A long op-sequence with everything except the user's own calls done up
     * front: each op's method or constructor resolved, its arguments coerced,
     * its void-ness known.
     *
     * Why the split matters: the judge times the op loop, and a design
     * problem's complexity can only be enforced if that timing measures the
     * user's code. Resolving and coercing inside the loop cost ~0.35 us/op —
     * a class whose methods do nothing took ~55 ms for 150k ops, as much as a
     * correct LRU cache — so the harness, not the solution, dominated the clock.
     */
    public static final class Plan {
        final Constructor<?>[] ctors;
        final Method[] methods;
        final Object[][] args;
        final boolean[] isVoid;

        Plan(int n) {
            ctors = new Constructor<?>[n];
            methods = new Method[n];
            args = new Object[n][];
            isVoid = new boolean[n];
        }
    }

    /** Untimed: resolve and coerce every op of a bulk sequence. */
    public static Plan prepare(Class<?> cls, String ctorName, List<Object[]> ops) throws Exception {
        Plan p = new Plan(ops.size());
        Map<String, Method> cache = new HashMap<>();
        for (int i = 0; i < ops.size(); i++) {
            Object[] op = ops.get(i);
            String name = (String) op[0];
            Object[] raw = Arrays.copyOfRange(op, 1, op.length);
            if (name.equals(ctorName)) {
                Constructor<?> c = findCtor(cls, raw.length);
                p.ctors[i] = c;
                p.args[i] = coerce(c.getParameterTypes(), raw);
                continue;
            }
            Method m = cache.get(name + "/" + raw.length);
            if (m == null) {
                m = find(cls, name, raw.length);
                cache.put(name + "/" + raw.length, m);
            }
            p.methods[i] = m;
            p.args[i] = coerce(m.getParameterTypes(), raw);
            p.isVoid[i] = m.getReturnType() == void.class;
        }
        return p;
    }

    /** Timed: nothing but the user's constructor and method calls. */
    public static List<Object> execute(Plan p) throws Exception {
        int n = p.args.length;
        List<Object> outs = new ArrayList<>(n);
        Object obj = null;
        for (int i = 0; i < n; i++) {
            if (p.ctors[i] != null) {
                obj = p.ctors[i].newInstance(p.args[i]);
                outs.add(null);
            } else {
                Object r = p.methods[i].invoke(obj, p.args[i]);
                outs.add(p.isVoid[i] ? null : r);
            }
        }
        return outs;
    }

    private static Constructor<?> findCtor(Class<?> cls, int arity) throws NoSuchMethodException {
        for (Constructor<?> c : cls.getDeclaredConstructors()) {
            if (c.getParameterCount() == arity) {
                c.setAccessible(true);
                return c;
            }
        }
        throw new NoSuchMethodException(
            cls.getSimpleName() + " has no constructor taking " + arity + " argument(s)");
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
