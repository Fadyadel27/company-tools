using UnityEngine;

public class CompanyDirector : MonoBehaviour
{
    void Update()
    {
        // عند الضغط بزر الماوس الأيسر على موظف
        if (Input.GetMouseButtonDown(0))
        {
            Ray ray = Camera.main.ScreenPointToRay(Input.mousePosition);
            if (Physics.Raycast(ray, out RaycastHit hit))
            {
                EmployeeAI employee = hit.collider.GetComponent<EmployeeAI>();
                if (employee != null)
                {
                    // إعطاء أمر للموظف يستغرق 5 ثوانٍ
                    employee.AssignTask("تجهيز التقرير المالي", 5f);
                }
            }
        }
    }
}
