import java.util.*;

class MinStack {
    private final Deque<Integer> st = new ArrayDeque<>();
    private final Deque<Integer> mins = new ArrayDeque<>();

    public MinStack() {}

    public void push(int val) {
        st.push(val);
        mins.push(mins.isEmpty() ? val : Math.min(val, mins.peek()));
    }

    public void pop() {
        st.pop();
        mins.pop();
    }

    public int top() {
        return st.peek();
    }

    public int getMin() {
        return mins.peek();
    }
}
