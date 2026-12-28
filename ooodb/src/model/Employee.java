package model;

public class Employee {
    private int    employeeId;
    private String name;
    private String position;    // admin / sales / manager
    private String phone;

    public Employee() {}

    public Employee(int employeeId, String name, String position, String phone) {
        this.employeeId = employeeId;
        this.name       = name;
        this.position   = position;
        this.phone      = phone;
    }

    public int getEmployeeId() { return employeeId; }
    public String getName()    { return name; }
    public String getPosition(){ return position; }

    @Override
    public String toString() { return String.format("Employee[%d] %s (%s)", employeeId, name, position); }
}
