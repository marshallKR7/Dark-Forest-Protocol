import java.lang.reflect.*;
import java.util.*;

/**
 * Dispatch for `design` problems (LRU Cache, Min Stack, Trie, ...). The test
 * data is an op-sequence, so the arity is only known at runtime — reflection is
 * the honest tool here. Matching is by name + arg count; Method.invoke handles
 * the unboxing, which is why Integer args bind fine to int parameters.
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
        for (Method m : target.getClass().getDeclaredMethods()) {
            if (m.getName().equals(name) && m.getParameterCount() == args.length) {
                m.setAccessible(true);
                Object r = m.invoke(target, coerce(m.getParameterTypes(), args));
                return m.getReturnType() == void.class ? null : r;
            }
        }
        throw new NoSuchMethodException(
            "no method " + name + " taking " + args.length + " argument(s) on "
            + target.getClass().getSimpleName());
    }

    /** Narrows boxed Integers where the signature actually wants a double. */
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
