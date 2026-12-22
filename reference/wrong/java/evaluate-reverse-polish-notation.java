import java.util.*;

class Solution {
    public int evalRPN(String[] tokens) {
        Deque<Integer> st = new ArrayDeque<>();
        for (String t : tokens) {
            switch (t) {
                case "+" -> st.push(st.pop() + st.pop());
                case "-" -> { int b = st.pop(), a = st.pop(); st.push(a - b); }
                case "*" -> st.push(st.pop() * st.pop());
                case "/" -> { int b = st.pop(), a = st.pop(); st.push(Math.floorDiv(a, b)); }
                default -> st.push(Integer.parseInt(t));
            }
        }
        return st.pop();
    }
}
