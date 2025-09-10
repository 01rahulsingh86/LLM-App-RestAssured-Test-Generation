package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for POST /pet/{petId}/uploadImage
 * Based on Swagger/OpenAPI specification
 */
public class UploadfileTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testUploadfileSuccess() {
        given()
            .contentType(ContentType.JSON)
            .body("{}")
        .when()
            .post("/pet/1/uploadImage")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testUploadfileMethodNotAllowed() {
        given()
        .when()
            .get("/pet/1/uploadImage")
        .then()
            .statusCode(405);
    }
}
