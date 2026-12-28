package model;

public class Supplier {
    private int    supplierId;
    private String name;
    private String phone;
    private String address;

    public Supplier() {}

    public Supplier(int supplierId, String name, String phone, String address) {
        this.supplierId = supplierId;
        this.name       = name;
        this.phone      = phone;
        this.address    = address;
    }

    public int getSupplierId() { return supplierId; }
    public String getName()    { return name; }

    @Override
    public String toString() { return String.format("Supplier[%d] %s", supplierId, name); }
}
