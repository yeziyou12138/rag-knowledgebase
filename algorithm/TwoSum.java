import java.util.HashMap;
import java.util.Map;

/**
 * LeetCode 1. 两数之和
 * 最优解：哈希表，时间 O(n)，空间 O(n)
 */
public class TwoSum {

    public int[] twoSum(int[] nums, int target) {
        // key = 数组里的数值，value = 它的下标
        Map<Integer, Integer> map = new HashMap<>();

        for (int i = 0; i < nums.length; i++) {
            int need = target - nums[i];          // 当前数需要配一个什么数
            if (map.containsKey(need)) {          // 这个需要的数之前出现过吗？
                return new int[]{map.get(need), i};
            }
            map.put(nums[i], i);                  // 没出现过，把当前数存进表
        }
        return new int[]{};                       // 题目保证一定有答案
    }

    public static void main(String[] args) {
        TwoSum solution = new TwoSum();
        int[] nums = {2, 7, 11, 15};
        int target = 9;
        int[] result = solution.twoSum(nums, target);
        System.out.println("结果：[" + result[0] + ", " + result[1] + "]"); // 期望 [0, 1]
    }
}
