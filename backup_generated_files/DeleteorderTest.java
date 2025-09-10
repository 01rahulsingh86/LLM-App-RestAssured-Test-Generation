package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for DELETE /store/order/{orderId}
 * Based on Swagger/OpenAPI specification
 */
public class DeleteorderTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testDeleteorderSuccess() {
        given()
        .when()
            .delete("/store/order/1")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testDeleteorderBadRequest() {
        given()
        .when()
            .delete("/store/order/1")
        .then()
            .statusCode(400);
    }

    @Test
    public void testDeleteorderNotFound() {
        given()
        .when()
            .delete("/store/order/999999")
        .then()
            .statusCode(404);
    }

    @Test
    public void testDeleteorderMethodNotAllowed() {
        given()
        .when()
            .get("/store/order/1")
        .then()
            .statusCode(405);
    }
}
